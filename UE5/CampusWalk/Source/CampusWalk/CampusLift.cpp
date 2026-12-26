#include "CampusWalk.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInterface.h"

namespace
{
    using CampusLibrary::LibraryLevels;
    // North-facing shaft at east 234.38, south 392.95 in the survey plan.
    constexpr double CarX = 20705., CarY = -16562.;
    constexpr double DoorSeconds = .85;
    constexpr double RideSpeed = 360.; // cm/s, plus soft starts and stops
    double Ease(double T) { return T*T*(3.-2.*T); }
}

void ACampusWalker::BuildLift()
{
    ACampusScene* Site = Route->Campus;
    Cabin = NewObject<USceneComponent>(Site);
    Cabin->SetupAttachment(Site->GetRootComponent());
    Cabin->SetMobility(EComponentMobility::Movable);
    Cabin->SetRelativeLocation(FVector(CarX,CarY,LiftZ));
    Cabin->RegisterComponent();
    auto Panel = [this,Site](USceneComponent* Parent, FVector At, FVector Size, uint32 RGB, bool Solid=false)
    {
        auto* Mesh = NewObject<UStaticMeshComponent>(Site);
        Mesh->SetupAttachment(Parent);
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetStaticMesh(BoxMesh);
        Mesh->SetMaterial(0,RGB == 0xfff5dc && Site->LiftLight() ? Site->LiftLight() : Site->Swatch(RGB));
        Mesh->SetCollisionEnabled(Solid ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
        Mesh->SetCollisionResponseToAllChannels(ECR_Block);
        Mesh->SetGenerateOverlapEvents(false);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetCastShadow(false);
        Mesh->SetRelativeLocation(At);
        Mesh->SetRelativeScale3D(Size*.01);
        Mesh->RegisterComponent();
        return Mesh;
    };
    // The threshold and landing doors remain part of each storey. Only the
    // aligned landing can unlock. A second sliding pair travels with the car.
    for (const double Z : LibraryLevels)
        for (int32 Side : {-1,1})
            LandingDoors.Add(Panel(Site->GetRootComponent(), {CarX+136.,CarY+55.*Side,Z+133.},
                {6.,109.6,265.}, 0xa4aba9,true));

    Panel(Cabin,{0,0,-6.},{278.,256.,13.},0xe5dfd2,true);
    Panel(Cabin,{0,0,272.},{277.,256.,8.},0xe8e3d8,true);
    Panel(Cabin,{0,0,267.},{180.,126.,2.},0xfff5dc);
    Panel(Cabin,{-134.,0,134.},{6.,256.,268.},0x91745b,true);
    for (int32 Side : {-1,1})
    {
        auto* Leaf = Panel(Cabin,{114.,Side*55.,133.},{5.,109.6,265.},0x6e7979,true);
        CarDoors.Add(Leaf);
        // Attach trim in the leaf's local scale so it follows both panels.
        auto Inlay = [Leaf,Side,&Panel](double Offset, double Z, double Width, double Height, uint32 Color)
        {
            const FVector Scale = Leaf->GetRelativeScale3D();
            Panel(Leaf,FVector(-3.,Side*(Offset-55.),Z-133.)/Scale,FVector(.65,Width,Height)/Scale,Color);
        };
        Inlay(1.5,133.,2.6,265.,0x283130);
        Inlay(8.,133.,.72,265.,0xc4a474);
        Inlay(100.,133.,.72,265.,0x364443);
        Inlay(54.,117.,91.,1.2,0xc4a474);
        Inlay(54.,121.,91.,2.4,0x374542);
        Inlay(54.,185.,91.,1.2,0xc4a474);
        Inlay(54.,189.,91.,2.4,0x374542);
        Panel(Cabin,{0,Side*125.,134.},{269.,6.,268.},0xbdb5aa,true);
        Panel(Cabin,{0,Side*109.,267.},{215.,6.,2.},0xfff5dc);
        Panel(Cabin,{-9.,Side*116.,99.},{216.,4.,5.},0xc8ab76);
        Panel(Cabin,{0,Side*110.,1.},{247.,3.,.5},0x796554);
        for (int X : {-85,-10,65})
            Panel(Cabin,{double(X),Side*121.,134.},{1.,1.,267.},0x544e44);
    }
    for (int Y : {-99,-66,-33,0,33,66,99})
        Panel(Cabin,{-130.,double(Y),134.},{1.,1.,267.},0x694a36);
    Panel(Cabin,{-128.,0,157.},{4.,92.,54.},0x124940);
    // The seven-segment number reflects the car's actual height. Looking
    // south towards the rear wall, screen right points west (negative Y).
    Panel(Cabin,{-125.,0,159.},{1.,63.,42.},0x0f2224);
    for (FVector2D Position : {FVector2D(0,14),{7,7},{7,-7},{0,-14},{-7,-7},{-7,7},{0,0}})
        LiftSegments.Add(Panel(Cabin,{-124.,12.-Position.X,159.+Position.Y},
            Position.X==0. ? FVector(.8,12.,2.4) : FVector(.8,2.4,11.),0xfff5dc));
    Panel(Cabin,{-124.,-5.,159.},{.8,2.4,30.},0xfff5dc);
    Panel(Cabin,{-124.,-13.,173.},{.8,14.,2.4},0xfff5dc);
    Panel(Cabin,{-124.,-11.,159.},{.8,10.,2.4},0xfff5dc);
    UpdateLiftDisplay();
    Panel(Cabin,{-120.,0,99.},{4.,229.,5.},0xc8ab76);
    Panel(Cabin,{51.,120.,132.},{34.,3.,96.},0x283f43);
    for (int I=0; I<8; ++I)
        Panel(Cabin,{44.+(I%2)*14.,118.,104.+(I/2)*14.},{7.,2.,6.},0xfff5dc);
    auto* Light = NewObject<UPointLightComponent>(Site);
    Light->SetupAttachment(Cabin);
    Light->SetMobility(EComponentMobility::Movable);
    Light->SetRelativeLocation(FVector(0,0,223.));
    Light->SetIntensityUnits(ELightUnits::Candelas);
    Light->SetIntensity(5.5f);
    Light->SetLightColor(FLinearColor(1.f,.91f,.78f));
    Light->SetAttenuationRadius(316.f);
    Light->SetCastShadows(false);
    Light->SetMaxDrawDistance(1500.f);
    Light->RegisterComponent();
}

void ACampusWalker::UpdateLiftDisplay()
{
    int32 Nearest = 1;
    while (Nearest < 8 && LiftZ > (LibraryLevels[Nearest-1]+LibraryLevels[Nearest])*.5) ++Nearest;
    if (Nearest == DisplayLevel) return;
    DisplayLevel = Nearest;
    static constexpr int32 Masks[] = {0x06,0x5b,0x4f,0x66,0x6d,0x7d,0x07,0x7f};
    for (int32 I=0; I<7; ++I)
        LiftSegments[I]->SetVisibility((Masks[Nearest-1] & (1<<I))!=0);
}

void ACampusWalker::SetLiftDoors(double Amount)
{
    DoorOpen = FMath::Clamp(Amount,0.,1.);
    for (int32 J=0; J<2; ++J)
    {
        const double Y = (J ? 1. : -1.)*(55.+Ease(DoorOpen)*111.);
        LandingDoors[(LiftLevel-1)*2+J]->SetRelativeLocation(FVector(CarX+136.,CarY+Y,LiftZ+133.));
        CarDoors[J]->SetRelativeLocation(FVector(114.,Y,133.));
    }
}

bool ACampusWalker::NearLift() const
{
    if (!Cabin || !LibraryFloor()) return false;
    const FVector P = GetActorLocation();
    return P.X >= CarX+62. && P.X < CarX+385. && FMath::Abs(P.Y-CarY) < 212.;
}

bool ACampusWalker::InCabin() const
{
    if (!Cabin) return false;
    const FVector P = GetActorLocation();
    return P.X > CarX-130. && P.X < CarX+62. && FMath::Abs(P.Y-CarY) < 122.
        && FMath::Abs(P.Z-LiftZ-94.)<121.;
}

void ACampusWalker::DispatchLift(int32 Level, bool bRide)
{
    if (LiftPhase != ELiftPhase::Idle || Level < 1 || Level > 8) return;
    LiftGoal = Level;
    if (Level == LiftLevel)
    {
        if (DoorOpen < 1.) LiftPhase = ELiftPhase::Opening;
        return;
    }
    if (bRide)
    {
        // Only lock a grounded passenger fully past the threshold. Retain XY
        // while the platform and capsule move along exactly the same curve.
        auto* Move = GetCharacterMovement();
        if (!InCabin() || !Move->IsMovingOnGround()) return;
        Move->StopMovementImmediately();
        SetBase(static_cast<FMovementBaseInterfaceData*>(nullptr));
        Move->DisableMovement();
        bPassenger = true;
    }
    LiftPhase = ELiftPhase::Closing;
}

void ACampusWalker::TickLift(float Delta)
{
    if (!Cabin || LiftPhase == ELiftPhase::Idle) return;
    const double Step = FMath::Min(double(Delta),.1);
    if (LiftPhase == ELiftPhase::Closing)
    {
        SetLiftDoors(DoorOpen-Step/DoorSeconds);
        if (DoorOpen == 0.)
        {
            LiftTime = 0.;
            LiftDuration = 1. + FMath::Abs(LibraryLevels[LiftGoal-1]-LiftZ)/RideSpeed;
            LiftPhase = ELiftPhase::Moving;
        }
    }
    else if (LiftPhase == ELiftPhase::Moving)
    {
        LiftTime = FMath::Min(LiftTime+Step,LiftDuration);
        // Trapezoidal velocity, one second to accelerate and decelerate.
        const double Left = LiftDuration-LiftTime;
        const double T = LiftTime < 1. ? .5*LiftTime*LiftTime :
            Left < 1. ? LiftDuration-1.-.5*Left*Left : LiftTime-.5;
        LiftZ = FMath::Lerp(LibraryLevels[LiftLevel-1], LibraryLevels[LiftGoal-1],T/(LiftDuration-1.));
        Cabin->SetRelativeLocation(FVector(CarX,CarY,LiftZ));
        UpdateLiftDisplay();
        if (bPassenger)
        {
            FVector P = GetActorLocation();
            P.Z = LiftZ+94.5;
            SetActorLocation(P,false,nullptr,ETeleportType::TeleportPhysics);
        }
        if (LiftTime >= LiftDuration)
        {
            LiftLevel = LiftGoal;
            LiftPhase = ELiftPhase::Opening;
        }
    }
    else
    {
        SetLiftDoors(DoorOpen+Step/DoorSeconds);
        if (DoorOpen == 1.)
        {
            LiftPhase = ELiftPhase::Idle;
            if (bPassenger)
            {
                bPassenger = false;
                GetCharacterMovement()->SetMovementMode(MOVE_Falling);
                FindStops();
                NotifyPlayer(FString::Printf(TEXT("已到达    /    %dF"), LiftLevel));
            }
        }
    }
}

void ACampusWalker::InteractLift()
{
    if (LiftPhase != ELiftPhase::Idle) return;
    if (InCabin())
    {
        if (!GetCharacterMovement()->IsMovingOnGround()) return;
        GetCharacterMovement()->StopMovementImmediately();
        bLiftMenu = true;
        return;
    }
    if (NearLift()) DispatchLift(LibraryFloor(),false);
}

FString ACampusWalker::LiftHint() const
{
    if (!bPassenger && !NearLift() && !InCabin()) return FString();
    switch (LiftPhase)
    {
        case ELiftPhase::Closing: return TEXT("电梯正在关门");
        case ELiftPhase::Moving:
            return FString::Printf(TEXT("%s    %.1f m    /    前往 %dF"),
                LiftGoal > LiftLevel ? TEXT("上行") : TEXT("下行"),LiftZ*.01,LiftGoal);
        case ELiftPhase::Opening: return FString::Printf(TEXT("%dF    /    正在开门"),LiftLevel);
        default:
            if (InCabin()) return TEXT("[E] 选择楼层    /    乘客电梯");
            if (LiftLevel==LibraryFloor() && DoorOpen==1.) return TEXT("请走入轿厢，按 E 选择楼层");
            return FString::Printf(TEXT("[E] 呼叫电梯    /    当前停在 %dF"),LiftLevel);
    }
}
