#include "CampusWalk.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "HAL/FileManager.h"
#include "ImageUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Misc/Paths.h"
#include "ProceduralMeshComponent.h"
#include "Serialization/Archive.h"

namespace CampusRig
{
    constexpr double Radius = 33.5;
    constexpr double FullTurn = 6.283185307179586;
    constexpr int32 JointCount = 9;
    constexpr int32 HeadPivot = JointCount + 2;
    constexpr int32 SkinJointCount = HeadPivot + 1;
    constexpr uint32 SolidMagic = 0x32305641u; // AV02: position, normal
    constexpr uint32 AtlasMagic = 0x33305641u; // AV03: position, normal, UV0
    // Rest pose in centimetres, relative to the pelvis. Both arms point down.
    const FVector BindOrigin[SkinJointCount] = {
        {0., 0., 0.}, {0., -18.6, 39.6}, {0., 18.6, 39.6},
        {0., -18.6, 9.2}, {0., 18.6, 9.2}, {0., -9., 0.}, {0., 9., 0.},
        {0., -9., -41.1}, {0., 9., -41.1},
        {0., -9., -79.9}, {0., 9., -79.9}, {1.63, 0., 48.3}
    };

    FProcMeshTangent MakeTangent(const FVector& N)
    {
        const FVector Axis = FMath::Abs(N.Z) < .9 ? FVector::UpVector : FVector::RightVector;
        return FProcMeshTangent(FVector::CrossProduct(Axis, N).GetSafeNormal(), false);
    }

    UMaterialInterface* LoadAtlas(UObject* Owner, UMaterialInterface* Parent, const FString& Path)
    {
        if (!Parent) return nullptr;
        UTexture2D* Texture = FImageUtils::ImportFileAsTexture2D(Path);
        if (!Texture) return nullptr;
        UMaterialInstanceDynamic* Instance = UMaterialInstanceDynamic::Create(Parent, Owner);
        if (!Instance) return nullptr;
        const FName Slot(TEXT("SlateUI"));
        Instance->SetTextureParameterValue(Slot, Texture);
        if (Instance->K2_GetTextureParameterValue(Slot) != Texture) return nullptr;
        return Instance;
    }

    // Joint origins in the packed assets are at the proximal end of each segment.
    // The mesh points along -Z at rest. Solve the middle hinge analytically.
    void TwoBones(USceneComponent* Proximal, USceneComponent* Distal,
                  const FVector& Start, const FVector& Goal, const FVector& Bend,
                  double First, double Second)
    {
        const FVector Diff = Goal - Start;
        const double D = FMath::Clamp(Diff.Size(), FMath::Abs(First - Second) + .001, First + Second - .0001);
        const FVector Axis = Diff.GetSafeNormal();
        const FVector InPlane = (Bend - Axis * FVector::DotProduct(Bend, Axis)).GetSafeNormal();
        const double H = (First*First + D*D - Second*Second) / (2. * D);
        const double W = FMath::Sqrt(FMath::Max(0., First*First - H*H));
        const FVector Mid = Start + Axis*H + InPlane*W;
        const FVector End = Start + Axis*D;
        Proximal->SetRelativeLocationAndRotation(Start, FQuat::FindBetweenVectors(-FVector::UpVector, Mid - Start));
        Distal->SetRelativeLocationAndRotation(Mid, FQuat::FindBetweenVectors(-FVector::UpVector, End - Mid));
    }

    void AlignTube(UStaticMeshComponent* Component, const FVector& A, const FVector& B, double Width)
    {
        Component->SetRelativeLocationAndRotation((A+B)*.5, FQuat::FindBetweenVectors(FVector::UpVector, B-A));
        Component->SetRelativeScale3D(FVector(Width, Width, (B-A).Size()) * .01);
    }

    // A circular tube in XZ, left-handed triangle order.
    void Rim(UProceduralMeshComponent* Mesh, int32 Section, double R, double R2, UMaterialInterface* Material)
    {
        constexpr int32 Sides = 48, CrossSection = 8;
        TArray<FVector> V, N;
        TArray<int32> F;
        for (int32 I = 0; I < Sides; ++I)
        {
            const double A = I * FullTurn / Sides;
            const FVector Dir(FMath::Cos(A), 0, FMath::Sin(A));
            for (int32 J = 0; J < CrossSection; ++J)
            {
                const double B = J * FullTurn / CrossSection;
                const FVector Normal = Dir*FMath::Cos(B) + FVector::RightVector*FMath::Sin(B);
                V.Add(Dir*R + Normal*R2);
                N.Add(Normal);
                const int32 A0 = I*CrossSection + J;
                const int32 B0 = ((I+1)%Sides)*CrossSection + J;
                const int32 A1 = I*CrossSection + (J+1)%CrossSection;
                const int32 B1 = ((I+1)%Sides)*CrossSection + (J+1)%CrossSection;
                F.Add(A0); F.Add(B0); F.Add(B1);
                F.Add(A0); F.Add(B1); F.Add(A1);
            }
        }
        Mesh->CreateMeshSection(Section, V, F, N, TArray<FVector2D>(), TArray<FColor>(),
                                TArray<FProcMeshTangent>(), false);
        Mesh->SetMaterial(Section, Material);
    }
}

// SK01 supplements AV03 with sparse skin weights. A rigid vertex needs no
// entry if it follows the joint owning its section. Store no UObject pointers
// here: the walker owns all components, including the currently hidden look.
struct FCampusSkin
{
    struct FWeight
    {
        uint32 Vertex;
        uint8 Joint[4];
        uint8 Amount[4];
    };
    static_assert(sizeof(FWeight) == 12);

    struct FSection
    {
        struct FGlovePoint { int32 Index; FVector P, N; };
        TArray<FGlovePoint> Grip;
        int32 Joint, Section;
        uint32 UsedJoints = 0;
        TArray<FWeight> Weights;
        TArray<FVector> BindPoints, BindNormals;
        TArray<FVector> Positions, Normals;
        TArray<FProcMeshTangent> Tangents;
    };
    TArray<FSection> Parts;
    FTransform LastPose[CampusRig::SkinJointCount];
    bool bFirstFrame = true;

    bool Read(const FString& Path, const TArray<FIntPoint>& Order,
              const TArray<TObjectPtr<UProceduralMeshComponent>>& Joints, int32 Start)
    {
        TUniquePtr<FArchive> File(IFileManager::Get().CreateFileReader(*Path));
        if (!File || File->TotalSize() < 8) return false;
        uint32 Magic = 0, Count = 0;
        *File << Magic << Count;
        if (File->IsError() || Magic != 0x31304b53u || Count != uint32(Order.Num())) return false;
        for (const FIntPoint& Id : Order)
        {
            if (File->TotalSize() - File->Tell() < 4) return false;
            uint32 Num = 0;
            *File << Num;
            if (File->IsError()) return false;
            if (!Num && Id.X != 3 && Id.X != 4) continue;
            const FProcMeshSection* Source = Joints[Start + Id.X]->GetProcMeshSection(Id.Y);
            const int64 Bytes = int64(Num) * sizeof(FWeight);
            if (!Source || Num > uint32(Source->ProcVertexBuffer.Num()) ||
                Bytes > File->TotalSize() - File->Tell()) return false;
            FSection& Part = Parts.AddDefaulted_GetRef();
            Part.Joint = Id.X;
            Part.Section = Id.Y;
            Part.UsedJoints = 1u << Id.X;
            Part.Weights.SetNumUninitialized(int32(Num));
            if (Bytes) File->Serialize(Part.Weights.GetData(), Bytes);
            if (File->IsError()) return false;
            const int32 Size = Source->ProcVertexBuffer.Num();
            TBitArray<> Seen(false, Size);
            Part.BindPoints.Reserve(Num);
            Part.BindNormals.Reserve(Num);
            for (const FWeight& W : Part.Weights)
            {
                if (W.Vertex >= uint32(Size) || Seen[W.Vertex]) return false;
                Seen[W.Vertex] = true;
                int32 Sum = 0;
                for (int32 I = 0; I < 4; ++I)
                {
                    if (!W.Amount[I]) continue;
                    if (W.Joint[I] >= CampusRig::SkinJointCount) return false;
                    Sum += W.Amount[I];
                    Part.UsedJoints |= 1u << W.Joint[I];
                }
                if (Sum != 255) return false;
                const FProcMeshVertex& V = Source->ProcVertexBuffer[W.Vertex];
                Part.BindPoints.Add(V.Position + CampusRig::BindOrigin[Id.X]);
                Part.BindNormals.Add(V.Normal);
            }
            Part.Positions.Reserve(Size);
            Part.Normals.Reserve(Size);
            Part.Tangents.Reserve(Size);
            for (const FProcMeshVertex& V : Source->ProcVertexBuffer)
            {
                if ((Id.X == 3 || Id.X == 4) && V.Position.Z < -21.)
                    Part.Grip.Add({Part.Positions.Num(), V.Position, V.Normal});
                Part.Positions.Add(V.Position);
                Part.Normals.Add(V.Normal);
                Part.Tangents.Add(V.Tangent);
            }
        }
        return !File->IsError() && File->Tell() == File->TotalSize();
    }

    void Update(const TArray<TObjectPtr<UProceduralMeshComponent>>& Joints, int32 Start, const double* FootPitch, bool bOnBike)
    {
        using namespace CampusRig;
        uint32 Changed = 0;
        for (int32 I = 0; I < SkinJointCount; ++I)
        {
            // The two optional SK01 shoe pivots share each shin's endpoint,
            // but retain the pedal/ground plane orientation. The corresponding
            // AV03 sections stay attached to the two physical shin components.
            FTransform Current;
            if (I < JointCount)
                Current = Joints[Start + I]->GetRelativeTransform();
            else if (I < HeadPivot)
                Current = FTransform(FRotator(FootPitch[I - JointCount], 0., 0.).Quaternion(),
                    LastPose[I - 2].TransformPosition(BindOrigin[I] - BindOrigin[I - 2]));
            else
            {
                // The body leans forward to reach the handlebars. Keep the eye
                // line close to horizontal and offset the second look's fringe.
                const FRotator Torso = LastPose[0].Rotator();
                const FRotator Gaze(Torso.Pitch * .12 + (Start ? 3. : 0.), Torso.Yaw * .36, 0.);
                Current = FTransform(Gaze.Quaternion(), LastPose[0].TransformPosition(BindOrigin[I]));
            }
            if (bFirstFrame || !LastPose[I].Equals(Current, 1.e-6))
            {
                LastPose[I] = Current;
                Changed |= 1u << I;
            }
        }
        bFirstFrame = false;
        if (!Changed) return;

        // Compose inverse bind -> pose -> inverse section once per joint.
        // Rigid vertices and UVs stay intact. Every frame starts from bind data.
        for (FSection& Part : Parts)
        {
            if (!(Part.UsedJoints & Changed)) continue;
            const FTransform ToLocal = LastPose[Part.Joint].Inverse();
            FTransform Remap[SkinJointCount];
            for (int32 I = 0; I < SkinJointCount; ++I)
                if (Part.UsedJoints & (1u << I))
                    Remap[I] = FTransform(-BindOrigin[I]) * LastPose[I] * ToLocal;
            for (int32 K = 0; K < Part.Weights.Num(); ++K)
            {
                const FWeight& W = Part.Weights[K];
                FVector P = FVector::ZeroVector, N = FVector::ZeroVector;
                for (int32 I = 0; I < 4; ++I)
                {
                    if (!W.Amount[I]) continue;
                    const double Influence = double(W.Amount[I]) / 255.;
                    const FTransform& Bone = Remap[W.Joint[I]];
                    P += Bone.TransformPosition(Part.BindPoints[K]) * Influence;
                    N += Bone.TransformVectorNoScale(Part.BindNormals[K]) * Influence;
                }
                N = N.GetSafeNormal(1.e-8, Part.BindNormals[K]);
                Part.Positions[W.Vertex] = P;
                Part.Normals[W.Vertex] = N;
                Part.Tangents[W.Vertex] = MakeTangent(N);
            }
            // The source has no finger bones. Roll the distal hand over the
            // actual swept grip, blending from the cuff in the local bind pose.
            const double Side = Part.Joint == 3 ? -1. : 1.;
            for (const auto& G : Part.Grip)
            {
                FVector P = G.P, N = G.N;
                if (bOnBike)
                {
                    const double Depth = -G.P.Z;
                    const double Blend = FMath::SmoothStep(21., 29.5, Depth);
                    const double Arc = FMath::Max(0., Depth-30.) / 3.05;
                    const double R = FMath::Max(1.83, 2.65 + .69*(Side*G.P.Y-1.));
                    const FVector Along(.1644, -.9864*Side, 0.), Ahead(.9864,.1644*Side,0.);
                    const FVector Radial = Ahead*FMath::Sin(Arc)+FVector::UpVector*FMath::Cos(Arc);
                    const FVector Tangent = Ahead*FMath::Cos(Arc)-FVector::UpVector*FMath::Sin(Arc);
                    const FVector Grip = FVector(38., Side*29.,114.) + Along*(G.P.X*.91) +
                        Ahead*FMath::Min(0., Depth-30.) + R*Radial;
                    const FVector NewN = Along*G.N.X + Radial*(Side*G.N.Y) - Tangent*G.N.Z;
                    P = FMath::Lerp(P,ToLocal.TransformPosition(Grip),Blend);
                    N = FMath::Lerp(N,ToLocal.TransformVectorNoScale(NewN),Blend).GetSafeNormal();
                }
                Part.Positions[G.Index] = P;
                Part.Normals[G.Index] = N;
                Part.Tangents[G.Index] = MakeTangent(N);
            }
            Joints[Start + Part.Joint]->UpdateMeshSection(Part.Section, Part.Positions, Part.Normals,
                TArray<FVector2D>(), TArray<FColor>(), Part.Tangents);
        }
    }
};

bool ACampusWalker::MakeRider()
{
    if (!BoxMesh || !PipeMesh || !BallMesh) return false;
    for (int32 J = 0; J < 2 * CampusRig::JointCount; ++J)
    {
        auto* Joint = NewObject<UProceduralMeshComponent>(this);
        Joint->SetupAttachment(Body);
        Joint->SetMobility(EComponentMobility::Movable);
        Joint->SetGenerateOverlapEvents(false);
        Joint->SetCanEverAffectNavigation(false);
        Joint->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Joint->SetVisibility(false);
        Joints.Add(Joint);
    }
    if (!ReadLook(0, TEXT("girl.bin")) || !ReadLook(1, TEXT("boy.bin"))) return false;
    for (const auto& Joint : Joints)
    {
        if (!Joint->GetNumSections()) return false;
        Joint->RegisterComponent();
    }
    MakeCycle();
    return true;
}

bool ACampusWalker::ReadLook(int32 LookId, const TCHAR* FileName)
{
    const FString Path = FPaths::Combine(FPaths::ProjectContentDir(), TEXT("CampusData"), FileName);
    TUniquePtr<FArchive> Stream(IFileManager::Get().CreateFileReader(*Path));
    if (!Stream || Stream->TotalSize() < 8) return false;
    uint32 Magic = 0, Count = 0;
    *Stream << Magic << Count;
    const bool bHasUV = Magic == CampusRig::AtlasMagic;
    if (Stream->IsError() || (!bHasUV && Magic != CampusRig::SolidMagic) || !Count || Count > 5000)
        return false;
    const int32 StrideFloats = bHasUV ? 8 : 6;
    TArray<FIntPoint> SectionOrder;
    UMaterialInterface* Atlas = nullptr;
    if (bHasUV)
    {
        SectionOrder.Reserve(Count);
        const FString TexturePath = FPaths::ChangeExtension(Path, TEXT("png"));
        Atlas = CampusRig::LoadAtlas(this, AtlasMaterial, TexturePath);
        if (!Atlas)
            UE_LOG(LogTemp, Warning, TEXT("Cannot bind character atlas %s. Using section colors."), *TexturePath);
    }
    for (uint32 K = 0; K < Count; ++K)
    {
        uint32 JointId = 0, RGB = 0, NV = 0, NI = 0;
        *Stream << JointId << RGB << NV << NI;
        const int64 VertexBytes = int64(NV) * StrideFloats * sizeof(float);
        const int64 Bytes = VertexBytes + int64(NI) * sizeof(int32);
        if (Stream->IsError() || JointId >= uint32(CampusRig::JointCount) || NV < 3 ||
            NV > 2000000 || NI < 3 || NI > 6000000 || NI % 3 || Bytes > Stream->TotalSize() - Stream->Tell())
            return false;
        TArray<float> Samples;
        TArray<int32> Faces;
        Samples.SetNumUninitialized(int32(NV) * StrideFloats);
        Faces.SetNumUninitialized(NI);
        Stream->Serialize(Samples.GetData(), VertexBytes);
        Stream->Serialize(Faces.GetData(), int64(NI) * sizeof(int32));
        if (Stream->IsError()) return false;
        for (int32 I : Faces) if (uint32(I) >= NV) return false;
        TArray<FVector> Positions, Normals;
        TArray<FVector2D> UV0;
        TArray<FProcMeshTangent> Tangents;
        Positions.Reserve(NV);
        Normals.Reserve(NV);
        Tangents.Reserve(NV);
        if (bHasUV) UV0.Reserve(NV);
        for (int32 Offset = 0; Offset < Samples.Num(); Offset += StrideFloats)
        {
            const float* S = Samples.GetData() + Offset;
            const FVector P(S[0], S[1], S[2]), N(S[3], S[4], S[5]);
            if (P.ContainsNaN() || N.ContainsNaN()) return false;
            if (bHasUV)
            {
                if (!FMath::IsFinite(S[6]) || !FMath::IsFinite(S[7])) return false;
                UV0.Emplace(S[6], S[7]); // Already in UE texture coordinates.
            }
            Positions.Add(P);
            Normals.Add(N);
            Tangents.Add(CampusRig::MakeTangent(N));
        }
        UProceduralMeshComponent* Joint = Joints[CampusRig::JointCount*LookId + int32(JointId)];
        const int32 Section = Joint->GetNumSections();
        Joint->CreateMeshSection(Section, Positions, Faces, Normals, UV0,
                                 TArray<FColor>(), Tangents, false);
        Joint->SetMaterial(Section, Atlas ? Atlas : Route->Campus->Swatch(RGB));
        if (bHasUV) SectionOrder.Emplace(int32(JointId), Section);
    }
    if (Stream->Tell() != Stream->TotalSize() || Stream->IsError()) return false;
    bTexturedLook[LookId] = bHasUV;
    if (bHasUV)
    {
        const FString SkinPath = FPaths::ChangeExtension(Path, TEXT("skin"));
        if (IFileManager::Get().FileExists(*SkinPath))
        {
            auto Skin = MakeShared<FCampusSkin>();
            if (!Skin->Read(SkinPath, SectionOrder, Joints, CampusRig::JointCount * LookId))
            {
                UE_LOG(LogTemp, Warning, TEXT("Invalid SK01 file %s. Keeping rigid segments."), *SkinPath);
            }
            else if (!Skin->Parts.IsEmpty())
            {
                Skins[LookId] = Skin;
            }
        }
    }
    return true;
}

void ACampusWalker::MakeCycle()
{
    const uint32 Tangerine = 0xe66531, Steel = 0x87979f, Dark = 0x152328, Cream = 0xffe2bc;
    auto Solid = [this](USceneComponent* Parent, UStaticMesh* ShapeMesh, uint32 RGB, FVector Local, FVector Size)
    {
        UStaticMeshComponent* Part = NewObject<UStaticMeshComponent>(this);
        Part->SetupAttachment(Parent);
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCanEverAffectNavigation(false);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetStaticMesh(ShapeMesh);
        Part->SetMaterial(0, Route->Campus->Swatch(RGB));
        Part->SetRelativeLocation(Local);
        Part->SetRelativeScale3D(Size*.01);
        Part->RegisterComponent();
        return Part;
    };
    auto Tube = [this, &Solid](USceneComponent* Parent, FVector A, FVector B, double Width, uint32 RGB)
    {
        auto* Part = Solid(Parent, PipeMesh, RGB, FVector::ZeroVector, FVector::OneVector);
        CampusRig::AlignTube(Part, A, B, Width);
        return Part;
    };

    for (const double X : {-46., 62.})
    {
        auto* Wheel = NewObject<UProceduralMeshComponent>(this);
        Wheel->SetupAttachment(Cycle);
        Wheel->SetRelativeLocation(FVector(X, 0., CampusRig::Radius));
        Wheel->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Wheel->SetCanEverAffectNavigation(false);
        Wheel->SetMobility(EComponentMobility::Movable);
        CampusRig::Rim(Wheel, 0, 31.1, 2.4, Route->Campus->Swatch(Dark));
        CampusRig::Rim(Wheel, 1, 28.8, 1.1, Route->Campus->Swatch(Steel));
        Wheel->RegisterComponent();
        Wheels.Add(Wheel);
        Tube(Wheel, FVector(0,-6,0), FVector(0,6,0), 5., Steel);
        for (int32 I = 0; I < 8; ++I)
        {
            const double A = I*CampusRig::FullTurn / 16;
            FVector Spoke(28.8*FMath::Cos(A), 0, 28.8*FMath::Sin(A));
            Tube(Wheel, -Spoke, Spoke, .46, Steel);
        }
        Solid(Wheel, BoxMesh, Cream, FVector(24,0,0), FVector(5,1,2.8));
    }
    const FVector Axle(0,0,30.5), Top(-13,0,77), Stem(44,0,82);
    Tube(Cycle, Axle, FVector(-16,0,88), 4., Dark);
    Tube(Cycle, Axle, Top, 5., Tangerine);
    Tube(Cycle, Axle, Stem, 5.3, Tangerine);
    // Low step-through tube leaves clearance for the moving skirt and knees.
    Tube(Cycle, FVector(-7,0,55), FVector(20,0,57), 3.4, Tangerine);
    Tube(Cycle, FVector(20,0,57), Stem, 3.4, Tangerine);
    Tube(Cycle, FVector(47,0,75), FVector(38,0,109), 4., Steel);
    Tube(Cycle, FVector(38,0,109), FVector(46,0,113), 3.3, Dark);
    Tube(Cycle, FVector(46,-17,113), FVector(46,17,113), 2.5, Steel);
    Solid(Cycle, BallMesh, Dark, FVector(-18,0,88), FVector(22,15,5));
    Solid(Cycle, BallMesh, Cream, FVector(45,0,100), FVector(8,7,7));
    for (const double S : {-1., 1.})
    {
        FVector Rear(-46,5*S,CampusRig::Radius), Front(62,5*S,CampusRig::Radius);
        Tube(Cycle, Rear, Top, 2.4, Tangerine);
        Tube(Cycle, Rear, FVector(0, 5*S,30.5), 2.4, Tangerine);
        Tube(Cycle, Front, FVector(47,4*S,76), 2.9, Tangerine);
        Tube(Cycle, FVector(46,S*17,113), FVector(39,S*23,114), 2.5, Steel);
        Tube(Cycle, FVector(39,S*23,114), FVector(37,S*35,114), 3.5, Dark);
        Tube(Cycle, Axle, FVector(0, S*8., 30.5), 3.2, Steel);
        Cranks.Add(Tube(Cycle, Axle, Axle + FVector(16,0,0), 2., Steel));
        Pedals.Add(Solid(Cycle, BoxMesh, Dark, Axle, FVector(9,12,2.1)));
    }
}

void ACampusWalker::Pose(float Delta)
{
    using namespace CampusRig;
    const FVector Velocity = GetVelocity();
    const double Speed = Velocity.Size2D();
    const bool bAir = GetCharacterMovement()->IsFalling();
    const FVector LocalVelocity = GetActorQuat().UnrotateVector(Velocity);
    // Drive the cycle from measured ground displacement. Preserve the last
    // heading as we ease to a halt, instead of snapping the feet to the hips.
    if (Speed > .1) GaitHeading = FVector(LocalVelocity.X, LocalVelocity.Y, 0).GetSafeNormal();
    const FVector Move = GaitHeading;
    const int32 StartIndex = JointCount*Style;
    Running = FMath::FInterpTo(Running, bRiding ? 0. : FMath::SmoothStep(195., 420., Speed), Delta, 11.);
    Gait = FMath::FInterpTo(Gait, FMath::SmoothStep(0., 92., Speed), Delta, 18.);
    const double Run = Running;
    const double Weight = Gait;
    const double StrideSize = (Style ? 146. : 136.) + 111. * Run;
    const double Contact = .54 - .26 * Run;
    double FootPitch[2] = {};
    Breath += Delta * 2.8;
    if (bRiding)
    {
        WheelAngle = FMath::Fmod(WheelAngle + LocalVelocity.X*Delta/Radius, FullTurn);
        PedalAngle = FMath::Fmod(PedalAngle + FMath::Clamp(LocalVelocity.X/116.,-8.,9.6)*Delta, FullTurn);
        for (const auto& Wheel : Wheels)
            Wheel->SetRelativeRotation(FRotator(-FMath::RadiansToDegrees(WheelAngle), 0., 0.));
    }
    else if (!bAir)
    {
        Stride = FMath::Fmod(Stride + Speed*Delta*FullTurn/StrideSize, FullTurn);
    }

    // Each plant travels back by exactly the distance advanced by the capsule.
    // The swing is a Hermite curve with matching heel and toe velocities.
    const double Sway = FMath::Sin(Stride) * Weight;
    const double Drive = FMath::Cos(Stride) * Weight;
    const double Breathing = .32 * FMath::Sin(Breath) * (1.-Weight);
    const double HipLevel = 89.0 + Breathing - (1.55 + Run * 1.35)*Weight
                          - (3.6 - Run*1.3)*Drive*Drive;
    FVector Hips = bRiding ? FVector(-15., .52*FMath::Sin(PedalAngle), 97.3 + Weight*.31*FMath::Cos(2.*PedalAngle)) :
                         FVector(0., -Sway*1.36, bAir ? 86. : HipLevel);
    const FQuat Lean = FRotator(bRiding ? -21. : -2.*Weight-Run*9.,
        bRiding ? 1.7*FMath::Sin(PedalAngle) : -4.0*Drive*Move.X,
        bRiding ? 1.2*FMath::Sin(PedalAngle) : -1.15*Sway).Quaternion();
    FVector Ankle[2];
    for (int32 Side = 0; Side < 2; ++Side)
    {
        const double S = Side ? 1. : -1.;
        if (bRiding)
        {
            const FVector Center(0., S*8., 30.5);
            const FVector Pedal = Center + FVector(S*15.2*FMath::Sin(PedalAngle), 0.,
                                                     S*15.2*FMath::Cos(PedalAngle));
            AlignTube(Cranks[Side], Center, Pedal, 2.);
            const FVector Platform = Pedal + FVector(0., S*6.6, 0.);
            Pedals[Side]->SetRelativeLocation(Platform);
            // Keep soles level and feet outboard of the crank, including at BDC.
            Ankle[Side] = Platform + FVector(-6.5, 0., 10.45);
            continue;
        }
        const double U = FMath::Fmod(Stride/FullTurn + Side*.5, 1.);
        const double T = FMath::Max(0., (U-Contact)/(1.-Contact));
        // During contact the heel settles first. Rotate the last part of
        // the stride around the ball of the foot, keeping that point stationary.
        const double Phase = FMath::Min(1., U/Contact);
        const double Heel = 8.2 - Run*4.1, Toe = -30. - Run*12.;
        const double A = (U < Contact
            ? Heel*(1.-FMath::SmoothStep(0.,.17,Phase)) + Toe*FMath::SmoothStep(.66,1.,Phase)
            : Toe+(Heel-Toe)*FMath::SmoothStep(.075,.81,T))*Weight;
        const double Rear = Contact*(.56 + Run*.02);
        const double SwingEase = T*T*(3.-2.*T);
        const double Return = T*(1.-T)*(1.-2.*T)*(1.-(1.1+2.9*Run)*T*(1.-T));
        const double X = (U < Contact ? Contact-Rear-U :
                         -Rear + Contact*SwingEase-(1.-Contact)*Return) * StrideSize * Weight;
        const double Lift = FMath::Square(FMath::Sin(PI*T)) * (7.1 + 14.*Run) *
                            (1.+(.30+.21*Run)*FMath::Cos(PI*T))*Weight;
        FootPitch[Side] = Move.X*A;
        const double Pivot = FootPitch[Side] < 0. ? (Style ? 22.1 : 15.8) : (Style ? -5.9 : -4.1);
        const double Pitch = FMath::DegreesToRadians(FootPitch[Side]);
        const double ToeX = Pivot*(1.-FMath::Cos(Pitch)) - 9.4*FMath::Sin(Pitch);
        const double ToeZ = 9.4*FMath::Cos(Pitch) - Pivot*FMath::Sin(Pitch);
        Ankle[Side] = FVector(ToeX, S*(9. + Lift*.027), ToeZ+Lift) + Move * X;
        if (bAir)
        {
            Ankle[Side] = FVector(S*17., S*10., S > 0 ? 26. : 19.);
            FootPitch[Side] = -14.;
        }
        else
        {
            const FVector D = Ankle[Side]-FVector(Hips.X, Hips.Y+S*9., 0.);
            Hips.Z = FMath::Min(Hips.Z, D.Z+FMath::Sqrt(FMath::Max(0., 79.72*79.72-D.SizeSquared2D())));
        }
    }
    Joints[StartIndex]->SetRelativeLocationAndRotation(Hips, Lean);
    for (int32 Side = 0; Side < 2; ++Side)
    {
        const double S = Side ? 1. : -1.;
        const FVector Shoulder = Hips + Lean.RotateVector(FVector(0., S*18.6, 39.6));
        const FVector Hip = Hips + FVector(0., S*9., 0.);
        FVector Palm(38., S*28.8, 116.3);
        if (!bRiding)
        {
            const double Swing = S*FMath::Cos(Stride-.27)*Weight*Move.X;
            const double Fore = (15.3+Run*10.8)*Swing + 4.3 + Run*12.;
            const double Reach = 59.9 - Run*12. - 2.*FMath::Max(0.,Swing);
            Palm = Shoulder + FVector(Fore, S*(5.65+.72*Weight),
                            -FMath::Sqrt(FMath::Max(450.,Reach*Reach-Fore*Fore-67.)));
            if (bAir) Palm = Shoulder + FVector(-S*23., S*17., -43.);
        }
        TwoBones(Joints[StartIndex+1+Side], Joints[StartIndex+3+Side],
                 Shoulder, Palm, FVector(-1., (bRiding?.5:.25)*S, bRiding?-1.:-.35), 30.4, 30.3);
        TwoBones(Joints[StartIndex+5+Side], Joints[StartIndex+7+Side],
                 Hip, Ankle[Side], FVector(1., (bRiding?.155:.055)*S, .12), 41.1, 38.8);
    }
    if ((!bEyesOnly || bRiding) && Skins[Style]) Skins[Style]->Update(Joints, StartIndex, FootPitch, bRiding);
}
