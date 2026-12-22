#include "CampusWalk.h"

#include "Components/DirectionalLightComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/World.h"
#include "Engine/Texture2D.h"
#include "TextureResource.h"
#include "GameFramework/PlayerStart.h"
#include "HAL/FileManager.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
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
            case 0xd9d3c3: case 0xc8bead: case 0xc6c1b5: return 320.;
            case 0x757d80: case 0x90ac65: return 480.;
            case 0xe0c9ad: case 0xcabfaf: case 0xf1ecdc: return 275.;
            case 0x377891: case 0x609bb1: return 355.;
            default: return 0.;
        }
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
        FRandomStream Random(int32(RGB ^ 198923));
        TArray<FColor> Pixels;
        Pixels.SetNumUninitialized(Size*Size);
        auto Channel = [](double C) { return uint8(FMath::Clamp(C,0.,255.)); };
        for (int32 Y=0; Y<Size; ++Y)
        {
            const double V = double(Y)*2.*PI/Size;
            for (int32 X=0; X<Size; ++X)
            {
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
                else if (RGB == 0x90ac65) L = .94 + .043*Cloud + .29*Grain;
                else if (RGB == 0x757d80) L = .92 + .012*Cloud + .24*Grain;
                else if (RGB == 0x377891 || RGB == 0x609bb1)
                    L = .89 + .095*FMath::Sin(V+.6) + .02*Cloud;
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
        Problem = TEXT("Cannot load Content/CampusData/campus.bin (SCV2)");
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
        Stop.Marker = FVector(FCString::Atod(*Fields[2]), FCString::Atod(*Fields[3]), 280.);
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
    if (Magic != 0x32564353u || Count == 0 || Count > 20000) return false;
    // SCV2 is little-endian. No per-vertex calls through the file system.
    for (uint32 Index = 0; Index < Count; ++Index)
    {
        uint32 Flags = 0, Color = 0, NV = 0, NI = 0;
        *Stream << Flags << Color << NV << NI;
        const int64 Bytes = int64(NV) * 24 + int64(NI) * 4;
        if (Stream->IsError() || Flags > 3 || NV < 3 || NV > 8000000 || NI < 3 ||
            NI > 24000000 || NI % 3 != 0 || Bytes > Stream->TotalSize() - Stream->Tell())
            return false;
        TArray<FPackedPoint> Packed;
        TArray<int32> Faces;
        Packed.SetNumUninitialized(NV);
        Faces.SetNumUninitialized(NI);
        Stream->Serialize(Packed.GetData(), int64(NV) * 24);
        Stream->Serialize(Faces.GetData(), int64(NI) * 4);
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
            if (Surface)
            {
                UV.Reserve(NV);
                for (int32 I=0; I<Positions.Num(); ++I)
                {
                    const FVector P = Positions[I] / Repeat;
                    const FVector N = Normals[I].GetAbs();
                    UV.Add(N.Z>.7 ? FVector2D(P.X,P.Y) : FVector2D(N.X>N.Y ? P.Y : P.X, -P.Z));
                }
            }
            Part->SetMaterial(0,Surface ? Surface : Swatch(Color));
        }
        Part->CreateMeshSection(0, Positions, Faces, Normals, UV,
            TArray<FColor>(), Tangents, bBlocks);
        Part->RegisterComponent();
    }
    return Stream->Tell() == Stream->TotalSize() && !Stream->IsError();
}
