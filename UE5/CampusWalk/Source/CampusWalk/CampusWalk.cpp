#include "CampusWalk.h"

#include "Components/DirectionalLightComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Engine/Scene.h"
#include "Engine/World.h"
#include "Engine/Texture2D.h"
#include "TextureResource.h"
#include "GameFramework/PlayerStart.h"
#include "HAL/FileManager.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/Compression.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"
#include "ProceduralMeshComponent.h"
#include "Serialization/Archive.h"
#include "UObject/ConstructorHelpers.h"

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, CampusWalk, "CampusWalk");

namespace
{
    // World-scale finishes are generated locally. A complete mip chain
    // keeps joints and grit stable when the camera is far from the surface.
    static double RepeatCm(uint32 RGB)
    {
        switch (RGB)
        {
            case 0xad5744: return 192.;
            case 0xf2f0ea: return 144.;
            case 0x8f382a: return 120.;
            case 0xdfd0b8: return 185.;
            case 0xbcb3a3: return 115.;
            case 0xdbd0bc: return 320.;  // library entrance stone
            case 0xe5d9c7: return 320.;  // library floor tiles
            case 0xb37c4f: case 0xd8aa73: case 0x985f39: return 155.;  // oak veneer and teak
            case 0x845445: case 0x41615d: case 0x526587: case 0xa67e47: return 204.8;  // books
            case 0x368ec0: return 355.;  // east curtain wall
            case 0xd9d3c3: case 0xc8bead: case 0xc6c1b5: return 320.;
            case 0x757d80: case 0x90ac65: return 480.;
            case 0xe0c9ad: case 0xcabfaf: case 0xf1ecdc: return 275.;
            case 0x377891: case 0x609bb1: case 0x2a79a8: case 0x2b7a69: return 355.;
            default: return 0.;
        }
    }

    // Material IDs and shelf pitch come from scripts/reading.py. The entire
    // face of a book run shares a mipmapped texture rather than individual
    // draw calls. V is measured up from the shelf to keep labels aligned.
    static FColor BookTexel(int32 X, int32 Y, uint32 RGB)
    {
        const bool bArchive = RGB == 0xa67e47;
        const int32 PairWidth = bArchive ? 32 : 20;
        const int32 Row = Y/128;
        const uint32 Hash = ((X/PairWidth + 73*Row) * 2654435761u) ^ RGB;
        const int32 Split = PairWidth/2 + (bArchive ? 0 : int32((Hash>>13)%7)-3);
        const int32 Col = X%PairWidth;
        const int32 U = Col < Split ? Col : Col-Split;
        const int32 Width = Col < Split ? Split : PairWidth-Split;
        const int32 V = Y%128;
        const uint32 Edition = Col < Split ? Hash : Hash*747796405u;
        const bool bLabel = U > 1 && U < Width-1;
        const FColor Gold(228,176,78), Parchment(239,225,195), Ink(44,44,39);
        if (!U || V > 105) return Ink;
        if (bArchive)
        {
            if (V==18 || V==21 || V==41 || V==91 || V==94) return Gold;
            if (V>=43 && V<=89 && bLabel)
                return U>=4 && U<Width-3 && V%6<4 && V%9 ? Gold : FColor(67,38,24);
            return FColor(126+Edition%35,83,50);
        }
        static const FColor Covers[] = {
            FColor(200,93,64), FColor(56,84,106), FColor(135,166,171), FColor(41,112,102),
            FColor(218,189,147), FColor(92,84,119), FColor(219,161,60), FColor(241,229,199),
            FColor(227,220,202), FColor(170,185,147), FColor(190,188,182), FColor(200,225,233)};
        const int32 Id = (Edition >> 10)%UE_ARRAY_COUNT(Covers);
        if (V > 92+int32((Edition>>14)%13)) return Ink;
        if (V>8 && V<27 && bLabel) return V==14 || V==17 || V==22 ? Ink : Parchment;
        if ((Edition&4) && V>=29 && V<=32) return FColor(181,65,36);
        if (V>=46 && V<74+int32(Edition%13) && U>=Width/2-1 && U<=Width/2+1 && V%6<4 && V%11)
            return Id<4 ? Parchment : Ink;
        return Covers[Id];
    }

    static UMaterialInstanceDynamic* FinishMaterial(UObject* Outer, UMaterialInterface* Parent, uint32 RGB)
    {
        if (!Parent) return nullptr;
        constexpr int32 Size = 512;
        UTexture2D* Tex = UTexture2D::CreateTransient(Size,Size,PF_B8G8R8A8);
        if (!Tex) return nullptr;
        Tex->NeverStream = true;
        Tex->SRGB = true;
        Tex->Filter = TF_Default;
        Tex->AddressX = TA_Wrap;
        Tex->AddressY = TA_Wrap;
        const FColor Base((RGB>>16)&255,(RGB>>8)&255,RGB&255,255);
        const bool bBooks = RepeatCm(RGB) == 204.8;
        FRandomStream Random(int32(RGB ^ 198923));
        TArray<FColor> Pixels;
        Pixels.SetNumUninitialized(Size*Size);
        auto Channel = [](double C) { return uint8(FMath::Clamp(C,0.,255.)); };
        for (int32 Y=0; Y<Size; ++Y)
        {
            const double V = double(Y)*2.*PI/Size;
            for (int32 X=0; X<Size; ++X)
            {
                if (bBooks) { Pixels[Y*Size+X] = BookTexel(X,Y,RGB); continue; }
                const double U = double(X)*2.*PI/Size;
                const double Grain = Random.FRand()-.5;
                const double Cloud = FMath::Sin(U+2.*V) + .65*FMath::Cos(4.*U-5.*V) + .28*FMath::Sin(11.*U+7.*V);
                double L = 1.+Cloud*.013+Grain*.052;
                if (RGB == 0xad5744)
                {
                    const int32 Col = (X+((Y/16)%2)*32)%Size;
                    L = 1.+ ((Col/64*37+Y/16*19)%17-8)*.009 + Grain*.086;
                    if (Col%64 < 2 || Y%16 < 2)
                    { Pixels[Y*Size+X] = FColor(179,137,112); continue; }
                }
                else if (RGB == 0xd9d3c3 || RGB == 0xc8bead || RGB == 0xc6c1b5)
                {
                    L = .985 + ((X/128*11+Y/64*7)%9-4)*.007 + Grain*.065 + .01*Cloud;
                    if (X%128 == 0 || Y%64 == 0) L *= .73;
                    else if (X%128 == 1 || Y%64 == 1) L *= 1.05;
                }
                else if (RGB == 0xf2f0ea)
                {
                    const int32 Col = (X+((Y/32)%2)*32)%Size;
                    L = .992 + ((Col/64*23+Y/32*13)%11-5)*.004 + Grain*.028;
                    if (Col%64 == 0 || Y%32 == 0) L *= .84;
                }
                else if (RGB == 0x8f382a)
                {
                    const double Ridge = .5 + .5*FMath::Cos(double(X)*2.*PI/32.);
                    L = .82 + .30*Ridge + Grain*.045;
                    if (Y%64 < 2) L *= .78;
                }
                else if (RGB == 0xdfd0b8)
                {
                    L = .95 + .035*FMath::Cos(7.*V+Cloud*1.8+2.*U) + Grain*.16;
                }
                else if (RGB == 0xbcb3a3)
                {
                    const int32 CX = X%32 - 16, CY = Y%32 - 16;
                    const double R2 = (CX*CX + CY*CY) / 256.;
                    L = (R2 < .62 ? 1.03 - .18*R2 : .76) + Grain*.09;
                }
                else if (RGB == 0x90ac65) L = .94 + .043*Cloud + .29*Grain;
                else if (RGB == 0x757d80) L = .92 + .012*Cloud + .24*Grain;
                else if (RGB == 0xdbd0bc || RGB == 0xe5d9c7)
                {
                    const bool bTreads = RGB == 0xdbd0bc;
                    const int32 Depth = bTreads ? 64 : 128;
                    L = .988 + .013*Cloud + (bTreads ? .12 : .036)*Grain;
                    if (X%128 == 0 || Y%Depth == 0) L *= bTreads ? .77 : .84;
                }
                else if (RGB == 0xb37c4f || RGB == 0xd8aa73 || RGB == 0x985f39)
                {
                    const double Fibre = V*49. + 2.8*Cloud + 2.*FMath::Cos(3.*U+V);
                    L = .983 + .035*FMath::Sin(Fibre) + .02*FMath::Cos(Fibre*2.) + .05*Grain;
                }
                else if (RGB == 0x377891 || RGB == 0x609bb1 || RGB == 0x2a79a8 ||
                         RGB == 0x2b7a69 || RGB == 0x368ec0)
                    L = .89 + .105*FMath::Sin(V+.6) + .025*Cloud;
                else if (RGB == 0xe0c9ad)
                    L += .014*FMath::Cos(16.*V+Cloud*2.+3.*U);
                Pixels[Y*Size+X] = FColor(Channel(L*Base.R), Channel(L*Base.G), Channel(L*Base.B));
            }
        }
        auto& Mips = Tex->GetPlatformData()->Mips;
        for (int32 N=Size; N>0; N/=2)
        {
            if (N != Size)
            {
                for (int32 Y=0; Y<N; ++Y)
                for (int32 X=0; X<N; ++X)
                {
                    const int32 J = 4*Y*N + 2*X;
                    const FColor A=Pixels[J], B=Pixels[J+1], C=Pixels[J+2*N], D=Pixels[J+2*N+1];
                    Pixels[Y*N+X] = FColor((A.R+B.R+C.R+D.R+2)/4, (A.G+B.G+C.G+D.G+2)/4,
                                            (A.B+B.B+C.B+D.B+2)/4);
                }
                Mips.Add(new FTexture2DMipMap(N,N,1));
            }
            auto& Bulk = Mips.Last().BulkData;
            Bulk.Lock(LOCK_READ_WRITE);
            FMemory::Memcpy(Bulk.Realloc(int64(N)*N*4),Pixels.GetData(),int64(N)*N*4);
            Bulk.Unlock();
        }
        Tex->UpdateResource();
        auto* Material = UMaterialInstanceDynamic::Create(Parent, Outer);
        Material->SetTextureParameterValue(TEXT("SlateUI"),Tex);
        return Material;
    }

    // Sky lighting alone leaves downward-facing panels almost black with
    // dynamic GI disabled. Bake the diffuse ceiling bounce into a repeating
    // 7 m bay and keep the fixtures above white in linear colour space.
    static UMaterialInstanceDynamic* CeilingMaterial(UObject* Outer, UMaterialInterface* Parent, bool bLamp)
    {
        const int32 Size = bLamp ? 4 : 256;
        UTexture2D* Tex = UTexture2D::CreateTransient(Size,Size,PF_FloatRGBA);
        if (!Tex) return nullptr;
        Tex->NeverStream = true;
        Tex->SRGB = false;
        Tex->Filter = TF_Bilinear;
        auto& Bulk = Tex->GetPlatformData()->Mips[0].BulkData;
        FFloat16Color* Pixels = static_cast<FFloat16Color*>(Bulk.Lock(LOCK_READ_WRITE));
        for (int32 Y=0; Y<Size; ++Y)
        for (int32 X=0; X<Size; ++X)
        {
            const double North = (X+.5)*7./Size-3.5;
            const double East = FMath::Max(0.,FMath::Abs((Y+.5)*7./Size-3.5)-1.2);
            const double R2 = North*North + East*East;
            const float Light = .255f + .19f/(1.f+float(R2)*2.3f);
            const FLinearColor Pixel = bLamp ? FLinearColor(3.1f,2.84f,2.37f)
                                            : FLinearColor(Light*1.026f,Light,Light*.915f);
            Pixels[Y*Size+X] = FFloat16Color(Pixel);
        }
        Bulk.Unlock();
        Tex->UpdateResource();
        auto* Material = UMaterialInstanceDynamic::Create(Parent, Outer);
        Material->SetTextureParameterValue(TEXT("Texture"),Tex);
        return Material;
    }

    struct FPackedPoint { float X, Y, Z, NX, NY, NZ; };
    static_assert(sizeof(FPackedPoint) == 24);
    FString DataPath(const TCHAR* File)
    {
        return FPaths::Combine(FPaths::ProjectContentDir(), TEXT("CampusData"), File);
    }
}

ACampusGameMode::ACampusGameMode()
{
    DefaultPawnClass = ACampusWalker::StaticClass();
    HUDClass = ACampusHUD::StaticClass();
}

AActor* ACampusGameMode::ChoosePlayerStart_Implementation(AController* Player)
{
    // Engine/Entry has no authored start. A temporary clear location also
    // avoids encroachment checks at the origin if the campus is loaded.
    return GetWorld()->SpawnActor<APlayerStart>(FVector(0, 0, 7000), FRotator::ZeroRotator);
}

void ACampusGameMode::StartPlay()
{
    // Assemble the scene before Super broadcasts BeginPlay to the pawn.
    Campus = GetWorld()->SpawnActor<ACampusScene>();
    if (!Campus || !Campus->ReadGeometry())
    {
        Problem = TEXT("Cannot load Content/CampusData/campus.bin (SCV2/3)");
    }
    TArray<FString> Lines;
    FFileHelper::LoadFileToStringArray(Lines, *DataPath(TEXT("stops.csv")));
    for (FString& Row : Lines)
    {
        Row.TrimStartAndEndInline();
        if (Row.IsEmpty()) continue;
        TArray<FString> Fields;
        Row.ParseIntoArray(Fields, TEXT(","), false);
        if (Fields.Num() != 7) continue;
        for (FString& Entry : Fields) Entry.TrimStartAndEndInline();
        FCampusStop Stop;
        Stop.Site = Fields[0].ToLower();
        if (Stop.Site != TEXT("s") && Stop.Site != TEXT("n")) continue;
        Stop.Title = Fields[1]; // Stable key for save games created in v0.3.
        static const TCHAR* Names[] = {
            TEXT("东门校名石"),TEXT("中心广场"),TEXT("尚知楼"),TEXT("尚学楼"),TEXT("南校区图书馆"),TEXT("南校区田径场"),
            TEXT("北校区入口"),TEXT("北校区图书馆"),TEXT("中心庭院"),TEXT("综合教学楼"),TEXT("北校区田径场"),TEXT("生活区")
        };
        Stop.DisplayName = Stops.Num() < int32(UE_ARRAY_COUNT(Names)) ? FString(Names[Stops.Num()]) : Stop.Title;
        // Keep the projected marker above the library's elevated east entrance.
        const double MarkerZ = Stop.Site == TEXT("s") && Stop.Title == TEXT("South Library")
            ? 530. + 240. : 280.;
        Stop.Marker = FVector(FCString::Atod(*Fields[2]), FCString::Atod(*Fields[3]), MarkerZ);
        Stop.Spawn = FVector(FCString::Atod(*Fields[4]), FCString::Atod(*Fields[5]), 165.);
        Stop.Yaw = FCString::Atof(*Fields[6]);
        Stops.Add(MoveTemp(Stop));
    }
    if (Stops.IsEmpty() && Problem.IsEmpty()) Problem = TEXT("Cannot load Content/CampusData/stops.csv");
    if (!Problem.IsEmpty()) UE_LOG(LogTemp, Error, TEXT("%s"), *Problem);
    Super::StartPlay();
}

ACampusScene::ACampusScene()
{
    auto* Origin = CreateDefaultSubobject<USceneComponent>(TEXT("Origin"));
    SetRootComponent(Origin);
    Origin->SetMobility(EComponentMobility::Static);
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Mat(
        TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
    Paint = Mat.Object;
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> TextureMat(
        TEXT("/Game/Characters/M_Uniform.M_Uniform"));
    Finish = TextureMat.Object;
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> LightMat(
        TEXT("/Engine/EngineMaterials/EmissiveTexturedMaterial.EmissiveTexturedMaterial"));
    Diffuser = LightMat.Object;

    auto* Sun = CreateDefaultSubobject<UDirectionalLightComponent>(TEXT("Afternoon"));
    Sun->SetupAttachment(Origin);
    Sun->SetMobility(EComponentMobility::Movable);
    Sun->SetRelativeRotation(FRotator(-40., -42., 0.));
    Sun->SetAtmosphereSunLight(true);
    Sun->SetLightColor(FLinearColor(1.f, .89f, .77f));
    Sun->SetIntensity(4.75f);
    Sun->SetDynamicShadowDistanceMovableLight(16800.f);
    Sun->SetDynamicShadowCascades(4);

    auto* Air = CreateDefaultSubobject<USkyAtmosphereComponent>(TEXT("Air"));
    Air->SetupAttachment(Origin);
    auto* Sky = CreateDefaultSubobject<USkyLightComponent>(TEXT("Sky"));
    Sky->SetupAttachment(Origin);
    Sky->SetMobility(EComponentMobility::Movable);
    Sky->SetIntensity(1.42f);
    Sky->SetRealTimeCapture(true);
}

UMaterialInterface* ACampusScene::Swatch(uint32 RGB)
{
    if (const auto* Found = Swatches.Find(RGB)) return Found->Get();
    if (!Paint) return nullptr;
    auto* Instance = UMaterialInstanceDynamic::Create(Paint, this);
    const FColor Color((RGB >> 16) & 255, (RGB >> 8) & 255, RGB & 255, 255);
    Instance->SetVectorParameterValue(TEXT("Color"), FLinearColor::FromSRGBColor(Color));
    Swatches.Add(RGB, Instance);
    return Instance;
}

bool ACampusScene::ReadGeometry()
{
    TUniquePtr<FArchive> Stream(IFileManager::Get().CreateFileReader(*DataPath(TEXT("campus.bin"))));
    if (!Stream || Stream->TotalSize() < 8) return false;
    uint32 Magic = 0, Count = 0;
    *Stream << Magic << Count;
    const bool bCompressed = Magic == 0x33564353u;
    bLiftShaft = bCompressed;
    if ((!bCompressed && Magic != 0x32564353u) || Count == 0 || Count > 20000) return false;
    // SCV3 retains SCV2's little-endian payloads, with a zlib block per
    // material. Decompress only the current section, even on a full campus.
    for (uint32 Index = 0; Index < Count; ++Index)
    {
        uint32 Flags = 0, Color = 0, NV = 0, NI = 0;
        *Stream << Flags << Color << NV << NI;
        const int64 Bytes = int64(NV) * 24 + int64(NI) * 4;
        if (Stream->IsError() || Flags > 3 || NV < 3 || NV > 8000000 || NI < 3 ||
            NI > 24000000 || NI % 3 != 0)
            return false;
        uint32 Stored = uint32(Bytes);
        if (bCompressed) *Stream << Stored;
        if (Stream->IsError() || !Stored || Stored > 288000000u || Stored > Stream->TotalSize()-Stream->Tell()) return false;
        TArray<FPackedPoint> Packed;
        TArray<int32> Faces;
        Packed.SetNumUninitialized(NV);
        Faces.SetNumUninitialized(NI);
        if (bCompressed)
        {
            TArray<uint8> Block, Raw;
            Block.SetNumUninitialized(Stored);
            Raw.SetNumUninitialized(int32(Bytes));
            Stream->Serialize(Block.GetData(), Stored);
            if (Stream->IsError() || !FCompression::UncompressMemory(NAME_Zlib, Raw.GetData(), Bytes,
                Block.GetData(), Stored)) return false;
            FMemory::Memcpy(Packed.GetData(), Raw.GetData(), int64(NV)*24);
            FMemory::Memcpy(Faces.GetData(), Raw.GetData()+int64(NV)*24, int64(NI)*4);
        }
        else
        {
            Stream->Serialize(Packed.GetData(), int64(NV) * 24);
            Stream->Serialize(Faces.GetData(), int64(NI) * 4);
        }
        if (Stream->IsError()) return false;
        for (int32 I : Faces) if (uint32(I) >= NV) return false;
        TArray<FVector> Positions, Normals;
        TArray<FProcMeshTangent> Tangents;
        Positions.Reserve(NV);
        Normals.Reserve(NV);
        Tangents.Reserve(NV);
        for (const FPackedPoint& V : Packed)
        {
            const FVector P(V.X, V.Y, V.Z), N(V.NX, V.NY, V.NZ);
            if (P.ContainsNaN() || N.ContainsNaN()) return false;
            Positions.Add(P);
            Normals.Add(N);
            const FVector Axis = FMath::Abs(N.Z) < .9 ? FVector::UpVector : FVector::RightVector;
            Tangents.Emplace(FVector::CrossProduct(Axis, N).GetSafeNormal(), false);
        }
        const bool bBlocks = (Flags & 1) != 0, bHiddenProxy = (Flags & 2) != 0;
        auto* Part = NewObject<UProceduralMeshComponent>(this);
        Part->SetupAttachment(GetRootComponent());
        Part->SetMobility(EComponentMobility::Static);
        Part->SetCanEverAffectNavigation(false);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCollisionObjectType(ECC_WorldStatic);
        Part->SetCollisionResponseToAllChannels(ECR_Block);
        Part->SetCollisionEnabled(bBlocks ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
        Part->bUseComplexAsSimpleCollision = true;
        Part->bUseAsyncCooking = false;
        Part->SetCastShadow(!bHiddenProxy);
        Part->SetVisibility(!bHiddenProxy);
        TArray<FVector2D> UV;
        if (!bHiddenProxy)
        {
            const double Repeat = RepeatCm(Color);
            UMaterialInterface* Surface = Repeat > 0. ? FinishMaterial(this,Finish,Color) : nullptr;
            if (Diffuser && (Color == 0xfff5dc || Color == 0xf9f6eb))
            {
                Surface = CeilingMaterial(this,Diffuser,Color == 0xfff5dc);
                if (Color == 0xfff5dc) LampMaterial = Surface;
                UV.Reserve(NV);
                for (const FVector& P : Positions)
                    UV.Emplace(P.X/700.+.5,(P.Y+18350.)/700.+.5);
                Part->SetCastShadow(false);
            }
            else if (Surface)
            {
                UV.Reserve(NV);
                for (int32 I=0; I<Positions.Num(); ++I)
                {
                    const FVector P = Positions[I] / Repeat;
                    const FVector N = Normals[I].GetAbs();
                    if (Repeat == 204.8 && N.Z<.7)
                    {
                        const double Z = Positions[I].Z;
                        const double Deck = Z<530. ? 18. : 530. + FMath::FloorToDouble((Z-530.)/450.)*450.;
                        UV.Emplace(N.X>N.Y ? P.Y : P.X, (Z-Deck-12.)/(4.*32.2));
                    }
                    else UV.Add(N.Z>.7 ? FVector2D(P.X,P.Y) : FVector2D(N.X>N.Y ? P.Y : P.X, -P.Z));
                }
            }
            Part->SetMaterial(0,Surface ? Surface : Swatch(Color));
        }
        Part->CreateMeshSection(0, Positions, Faces, Normals, UV,
            TArray<FColor>(), Tangents, bBlocks);
        Part->RegisterComponent();
    }
    if (Stream->Tell() != Stream->TotalSize() || Stream->IsError()) return false;

    // Library ceiling pools. The plan is east/south in metres. Orient each
    // cone down, bound it to one storey and cull before leaving the building.
    auto Downlight = [this](double East, double South, double Level, float Candela)
    {
        auto* Lamp = NewObject<USpotLightComponent>(this);
        Lamp->SetupAttachment(GetRootComponent());
        Lamp->SetMobility(EComponentMobility::Movable);
        Lamp->SetRelativeLocation(FVector((600.-South)*100., (East-400.)*100., Level+334.));
        Lamp->SetRelativeRotation(FRotator(-90., 0., 0.));
        Lamp->SetCastShadows(false);
        Lamp->SetLightColor(FLinearColor(1.f, .902f, .772f));
        Lamp->SetIntensityUnits(ELightUnits::Candelas);
        Lamp->SetIntensity(Candela);
        Lamp->SetAttenuationRadius(615.f);
        Lamp->SetInnerConeAngle(33.f);
        Lamp->SetOuterConeAngle(68.f);
        Lamp->SetMaxDrawDistance(2350.f);
        Lamp->SetMaxDistanceFadeRange(650.f);
        Lamp->RegisterComponent();
    };
    for (int32 Level = 0; Level < 8; ++Level)
    {
        const double Z = Level == 0 ? 18. : 530. + (Level - 1)*450.;
        Downlight(238.6, 374.8, Z, 16.f);
        Downlight(239., 383., Z, 17.f);
        Downlight(246., 383., Z, 17.f);
        Downlight(253., 383., Z, 17.f);
        if (Level < 7) Downlight(228.1, 374.8, Z + (Level == 0 ? 256. : 225.), 14.f);
    }
    Downlight(260., 383., 530., 17.f);
    Downlight(267., 383., 530., 17.f);
    return true;
}
