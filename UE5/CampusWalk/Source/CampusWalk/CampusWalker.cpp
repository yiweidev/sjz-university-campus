#include "CampusWalk.h"

#include "Camera/CameraComponent.h"
#include "Camera/CameraActor.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Input/SButton.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Widgets/Text/STextBlock.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/SOverlay.h"
#include "Widgets/SBoxPanel.h"
#include "Styling/CoreStyle.h"
#include "Components/CapsuleComponent.h"
#include "Components/SceneComponent.h"
#include "ProceduralMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

namespace
{
    const FString PassportSlot(TEXT("SJZU_CampusWalk_Stamps_01"));
    constexpr double StampRange = 800.;
    using CampusLibrary::LibraryLevels;
    const FKey* FloorKeys()
    {
        static const FKey Keys[] = {EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,
                                    EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight};
        return Keys;
    }
}

ACampusWalker::ACampusWalker()
{
    PrimaryActorTick.bCanEverTick = true;
    bUseControllerRotationYaw = true;
    GetCapsuleComponent()->InitCapsuleSize(36.f, 92.f);
    auto* Movement = GetCharacterMovement();
    Movement->MaxStepHeight = 28.f;
    Movement->JumpZVelocity = 435.f;
    Movement->AirControl = .28f;
    Movement->MaxWalkSpeed = 165.f;
    Movement->MaxAcceleration = 950.f;
    Movement->BrakingDecelerationWalking = 1050.f;

    Arm = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraArm"));
    Arm->SetupAttachment(GetRootComponent());
    Arm->SetRelativeLocation(FVector(0, 0, 63));
    Arm->bUsePawnControlRotation = true;
    Arm->ProbeSize = 12.f;
    Arm->TargetArmLength = 380.f;
    Eyes = CreateDefaultSubobject<UCameraComponent>(TEXT("CampusCamera"));
    Eyes->SetupAttachment(Arm, USpringArmComponent::SocketName);
    Eyes->bUsePawnControlRotation = false;
    Body = CreateDefaultSubobject<USceneComponent>(TEXT("Traveller"));
    Cycle = CreateDefaultSubobject<USceneComponent>(TEXT("Roadster"));
    Body->SetupAttachment(GetRootComponent());
    Cycle->SetupAttachment(GetRootComponent());
    Body->SetRelativeLocation(FVector(0, 0, -92));
    Cycle->SetRelativeLocation(FVector(0, 0, -92));

    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Ball(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cylinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    BoxMesh = Cube.Object;
    BallMesh = Ball.Object;
    PipeMesh = Cylinder.Object;
    // Keep the lit character material in packaged builds as well as the editor.
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Atlas(
        TEXT("/Game/Characters/M_Uniform.M_Uniform"));
    AtlasMaterial = Atlas.Object;
}

void ACampusWalker::BeginPlay()
{
    Super::BeginPlay();
    Route = GetWorld()->GetAuthGameMode<ACampusGameMode>();
    if (!Route || !Route->Problem.IsEmpty() || !Route->Campus)
    {
        GetCharacterMovement()->DisableMovement();
        return;
    }
    if (UGameplayStatics::DoesSaveGameExist(PassportSlot, 0))
        Passport = Cast<UCampusPassport>(UGameplayStatics::LoadGameFromSlot(PassportSlot, 0));
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(), TEXT("LibraryCheck"))) LibraryStep = 0;
    else if (FParse::Param(FCommandLine::Get(), TEXT("CampusCheck"))) TestFrame = 0;
#endif
    if (!Passport) Passport = NewObject<UCampusPassport>(this);
    if (!MakeRider())
    {
        Route->Problem = TEXT("Character data unavailable. Check girl.bin and boy.bin (AV02 / AV03).");
        UE_LOG(LogTemp, Error, TEXT("%s"), *Route->Problem);
        Passport = nullptr;
        GetCharacterMovement()->DisableMovement();
        return;
    }
    if (FParse::Param(FCommandLine::Get(), TEXT("Boy"))) Style = 1;
    if (Route->Campus->HasLiftShaft()) BuildLift();
    bEyesOnly = FParse::Param(FCommandLine::Get(), TEXT("FirstPerson"));
    SetView();
    Pose(0);
    UE_LOG(LogTemp, Display, TEXT("CampusWalk ready. Stops=%d Joints=%d Atlas=%d/%d Skin=%d/%d"),
        Route->Stops.Num(), Joints.Num(), int32(bTexturedLook[0]), int32(bTexturedLook[1]),
        int32(Skins[0].IsValid()), int32(Skins[1].IsValid()));
}

void ACampusWalker::EndPlay(const EEndPlayReason::Type Reason)
{
    if (Introduction && GetWorld() && GetWorld()->GetGameViewport())
        GetWorld()->GetGameViewport()->RemoveViewportWidgetContent(Introduction.ToSharedRef());
    Introduction.Reset();
    StudentNameBox.Reset();
    Super::EndPlay(Reason);
}

void ACampusWalker::Welcome()
{
    auto* PC = Cast<APlayerController>(Controller);
    auto* Viewport = GetWorld()->GetGameViewport();
    if (!PC || !Viewport) return;
    bFirstChoice = bEyesOnly;
    bEyesOnly = false;
    bPortrait = true;
    PortraitYaw = -9.f;
    PortraitPitch = -2.f;
    SetView();
    const auto Font = [](int32 Size, bool Bold = false)
    {
        return FCoreStyle::GetDefaultFontStyle(Bold ? "Bold" : "Regular", Size);
    };
    const FLinearColor Milk(.99f,.96f,.89f), Mint(.58f,.84f,.77f), Tangerine(1.f,.42f,.14f);
    // Avoid the editor theme's dark button tint in both preview and Shipping.
    static const FButtonStyle ChoiceStyle = FButtonStyle()
        .SetNormal(FSlateRoundedBoxBrush(FLinearColor(.88f,.88f,.88f), 5.f))
        .SetHovered(FSlateRoundedBoxBrush(FLinearColor::White, 5.f))
        .SetPressed(FSlateRoundedBoxBrush(FLinearColor(.72f,.72f,.72f), 5.f))
        .SetDisabled(FSlateRoundedBoxBrush(FLinearColor(.36f,.42f,.46f), 5.f));
    TSharedPtr<SButton> Start;
    auto Title = [&Font](const TCHAR* Value, int32 Size, FLinearColor Color, bool Bold = false) -> TSharedRef<SWidget>
    {
        return SNew(STextBlock).Text(FText::FromString(Value)).Font(Font(Size,Bold)).ColorAndOpacity(Color);
    };
    auto Pick = [this, &Title, Milk](int32 Choice, const TCHAR* Label) -> TSharedRef<SWidget>
    {
        return SNew(SButton)
            .ButtonStyle(&ChoiceStyle)
            .ButtonColorAndOpacity_Lambda([this,Choice]() { return FSlateColor(Style == Choice ?
                FLinearColor(.025f,.24f,.19f) : FLinearColor(.012f,.058f,.059f)); })
            .ContentPadding(FMargin(20,12))
            .HAlign(HAlign_Center)
            .OnClicked_Lambda([this,Choice]() {
                Style = Choice; SetView();
                return FReply::Handled();
            })[Title(Label,15,Milk,true)];
    };
    TSharedRef<SWidget> Card =
        SNew(SBox).WidthOverride(410)
        [
            SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
            .BorderBackgroundColor(FLinearColor(.009f,.055f,.052f,.95f)).Padding(FMargin(30,28))
            [
                SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()[Title(TEXT("CAMPUS WALK     /     SHIJIAZHUANG"),11,Tangerine,true)]
                + SVerticalBox::Slot().AutoHeight().Padding(0,13,0,4)[Title(TEXT("石院漫游"),31,Milk,true)]
                + SVerticalBox::Slot().AutoHeight()[Title(TEXT("南校区东门出发     ·     探索十二处地标"),14,Mint)]
                + SVerticalBox::Slot().AutoHeight().Padding(0,24,0,7)[Title(TEXT("你的名字"),14,Milk)]
                + SVerticalBox::Slot().AutoHeight()
                [
                    SAssignNew(StudentNameBox, SEditableTextBox)
                    .HintText(FText::FromString(TEXT("输入昵称，最多 12 个字符")))
                    .MaximumLength(12).Padding(FMargin(10,9)).Font(Font(16))
                    .OnTextCommitted_Lambda([this](const FText&, ETextCommit::Type Type)
                        { if (Type == ETextCommit::OnEnter) EnterCampus(Style); })
                ]
                + SVerticalBox::Slot().AutoHeight().Padding(0,20,0,7)[Title(TEXT("选择角色"),14,Milk)]
                + SVerticalBox::Slot().AutoHeight()
                [
                    SNew(SHorizontalBox)
                    + SHorizontalBox::Slot().FillWidth(1).Padding(0,0,5,0)[Pick(0,TEXT("女生   Girl 5"))]
                    + SHorizontalBox::Slot().FillWidth(1).Padding(5,0,0,0)[Pick(1,TEXT("男生   Boy 7"))]
                ]
                + SVerticalBox::Slot().AutoHeight().Padding(0,22,0,10)
                [
                    SAssignNew(Start, SButton).ButtonStyle(&ChoiceStyle).ButtonColorAndOpacity(Tangerine)
                    .IsEnabled_Lambda([this](){return StudentNameBox && !StudentNameBox->GetText().ToString().TrimStartAndEnd().IsEmpty();})
                    .HAlign(HAlign_Center).ContentPadding(FMargin(14,13))
                    .OnClicked_Lambda([this](){ EnterCampus(Style); return FReply::Handled(); })
                    [Title(TEXT("出发     Enter"),16,Milk,true)]
                ]
                + SVerticalBox::Slot().AutoHeight()[Title(TEXT("V  视角    G  广角    M  地图    B  自行车"),12,Mint)]
            ]
        ];
    EnterButton = Start;
    Introduction = SNew(SOverlay)
        + SOverlay::Slot().Padding(FMargin(24,16))
        [
            SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(.47f)
            [
                SNew(SScaleBox).Stretch(EStretch::ScaleToFit).StretchDirection(EStretchDirection::DownOnly)
                .HAlign(HAlign_Center).VAlign(VAlign_Center)[Card]
            ]
            + SHorizontalBox::Slot().FillWidth(.53f)[SNullWidget::NullWidget]
        ];
    // Shift the lens left, leaving the selected student on the right of the card.
    Arm->SocketOffset = FVector(0,-54.,0);
    Arm->TargetArmLength = 254.f;
    Viewport->AddViewportWidgetContent(Introduction.ToSharedRef(),50);
    PC->bShowMouseCursor = true;
    PC->SetInputMode(FInputModeUIOnly().SetWidgetToFocus(StudentNameBox).SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
}

void ACampusWalker::EnterCampus(int32 ChosenStyle)
{
    if (!Introduction || !StudentNameBox) return;
    StudentName = StudentNameBox->GetText().ToString().TrimStartAndEnd().Left(12);
    if (StudentName.IsEmpty()) return;
    auto* PC = Cast<APlayerController>(Controller);
    if (!PC) return;
    GetWorld()->GetGameViewport()->RemoveViewportWidgetContent(Introduction.ToSharedRef());
    Introduction.Reset();
    StudentNameBox.Reset();
    PC->bShowMouseCursor = false;
    PC->SetInputMode(FInputModeGameOnly());
    Style = ChosenStyle;
    bEyesOnly = bFirstChoice;
    bPortrait = false;
    Arm->SocketOffset = FVector::ZeroVector;
    SetView();
    Travel(0);
}

void ACampusWalker::FrameAtlas()
{
    if (!AtlasCamera) return;
    int32 X=0, Y=0;
    CastChecked<APlayerController>(Controller)->GetViewportSize(X,Y);
    const double Aspect = FMath::Max(.4, X / double(FMath::Max(1,Y)));
    const bool bSouth = Route->Stops[HomeIndex].Site == TEXT("s");
    const double HalfWidth = FMath::Max(bSouth ? 35000. : 28000., Aspect*(bSouth ? 55000. : 25000.));
    const double Height = HalfWidth * 1.33 / (AtlasZoom*FMath::Tan(PI/8.));
    AtlasCamera->SetActorLocationAndRotation(AtlasCenter + FVector(0,0,Height),FRotator(-90.,0,0));
}

void ACampusWalker::ShowAtlas(bool bOpen)
{
    auto* PC = CastChecked<APlayerController>(Controller);
    if (bOpen)
    {
        if (!AtlasCamera) AtlasCamera = GetWorld()->SpawnActor<ACameraActor>();
        if (!AtlasCamera) return;
        AtlasCamera->GetCameraComponent()->SetFieldOfView(45.f);
        AtlasCamera->GetCameraComponent()->bConstrainAspectRatio = false;
        const bool bSouth = Route->Stops[HomeIndex].Site == TEXT("s");
        AtlasCenter = bSouth ? FVector(-100.,200.,0.) : FVector(181900.,52970.,0.);
        AtlasZoom = 1.;
        FrameAtlas();
        GetCharacterMovement()->StopMovementImmediately();
        PedalSpeed = 0.f;
        PC->SetViewTarget(AtlasCamera);
        PC->bShowMouseCursor = true;
        PC->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false)
            .SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
    }
    else
    {
        PC->SetViewTarget(this);
        PC->bShowMouseCursor = false;
        PC->SetInputMode(FInputModeGameOnly());
    }
    bAtlas = bOpen;
}

// Only permit a walkable surface with enough space for a standing capsule.
// Reject roofs, trees, the void, and clicks outside the currently visible map.
bool ACampusWalker::JumpToGround(FVector Point)
{
    const bool bSouth = Route->Stops[HomeIndex].Site == TEXT("s");
    if (FMath::Abs(Point.X - (bSouth ? -100. : 181900.)) > (bSouth ? 54950. : 24950.) ||
        FMath::Abs(Point.Y - (bSouth ? 200. : 52970.)) > (bSouth ? 34550. : 27450.)) return false;
    FHitResult Hit;
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(CampusDestination), true, this);
    Point.Z = 0.;
    if (!GetWorld()->LineTraceSingleByChannel(Hit, Point+FVector(0,0,8000.),Point-FVector(0,0,100.),
                                              ECC_Visibility,Query)) return false;
    if (Hit.ImpactNormal.Z < .8 || Hit.ImpactPoint.Z > 170. || Hit.ImpactPoint.Z < -10.) return false;
    const FVector Goal = Hit.ImpactPoint + FVector(0,0,96.);
    if (GetWorld()->OverlapBlockingTestByChannel(Goal,FQuat::Identity,ECC_Pawn,
            FCollisionShape::MakeCapsule(39.f,92.f),Query)) return false;
    StopJumping();
    GetCharacterMovement()->StopMovementImmediately();
    PedalSpeed = 0.f;
    SetActorLocation(Goal,false,nullptr,ETeleportType::TeleportPhysics);
    GetCharacterMovement()->SetMovementMode(MOVE_Falling);
    FindStops();
    NotifyPlayer(TEXT("已到达"));
    return true;
}

int32 ACampusWalker::LibraryFloor() const
{
    // UE uses north/east in centimetres. Include only the interior and the
    // narrow landing in front of the open pair of doors, not the side wings.
    const FVector P = GetActorLocation();
    const double Feet = P.Z - GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    if (P.Y < -18825. || FMath::Abs(P.X - 21700.) > 4050. || Feet >= 3680.) return 0;
    if (P.Y > -14070.)
    {
        if (Feet < 440. || Feet > 970.) return 0;
        if (P.Y > -12784.)
            return P.Y <= -12250. && FMath::Abs(P.X - 21700.) <= 270. ? 2 : 0;
        if (FMath::Abs(P.X - 21700.) > 1805.) return 0;
    }
    for (int32 I=UE_ARRAY_COUNT(LibraryLevels)-1; I>=0; --I)
        if (Feet >= LibraryLevels[I] - 33.) return I+1;
    return 0;
}

bool ACampusWalker::LibraryShortcut(int32 Level)
{
    if (Level < 1 || Level > int32(UE_ARRAY_COUNT(LibraryLevels)) || !LibraryFloor()) return false;
    // Only use the east aisle beyond the balustrade, check the actual slab
    // and full standing clearance before leaving the current floor.
    const FVector Floor(21070., -16355., LibraryLevels[Level-1]);
    FHitResult Hit;
    const FCollisionQueryParams Query(SCENE_QUERY_STAT(LibraryLift), true, this);
    if (!GetWorld()->LineTraceSingleByChannel(Hit, Floor+FVector(0,0,35.), Floor-FVector(0,0,10.),
            ECC_Visibility, Query) || Hit.ImpactNormal.Z < .95 || FMath::Abs(Hit.ImpactPoint.Z-Floor.Z) > 3.)
        return false;
    const FVector Goal = Hit.ImpactPoint + FVector(0,0,96.);
    if (GetWorld()->OverlapBlockingTestByChannel(Goal,FQuat::Identity,ECC_Pawn,
            FCollisionShape::MakeCapsule(39.f,92.f),Query)) return false;
    StopJumping();
    GetCharacterMovement()->StopMovementImmediately();
    SetActorLocationAndRotation(Goal, FRotator(0.,113.,0.), false, nullptr, ETeleportType::TeleportPhysics);
    Controller->SetControlRotation(FRotator(bEyesOnly ? -4. : -10.,113.,0.));
    GetCharacterMovement()->SetMovementMode(MOVE_Falling);
    FindStops();
    NotifyPlayer(FString::Printf(TEXT("图书馆    /    %dF    电梯厅"), Level));
    return true;
}

void ACampusWalker::SetView()
{
    Arm->bDoCollisionTest = !bEyesOnly;
    Arm->bUsePawnControlRotation = !bPortrait;
    // Turn the subject to the camera for portraits, leaving the campus view
    // and movement heading intact. Both meshes pivot around the same origin.
    const FRotator Facing(0.f, bPortrait ? 180.f : 0.f, 0.f);
    Body->SetRelativeRotation(Facing);
    Cycle->SetRelativeRotation(Facing);
    if (bPortrait)
    {
        Arm->SetRelativeLocation(FVector(bRiding ? -8. : 0., 0., bRiding ? 7. : 49.));
        Arm->TargetArmLength = Introduction ? 254.f : bRiding ? 528.f : 186.f;
        Arm->SetRelativeRotation(FRotator(PortraitPitch, PortraitYaw, 0.f));
    }
    else
    {
        Arm->SetRelativeRotation(FRotator::ZeroRotator);
        Arm->SetRelativeLocation(bEyesOnly ? FVector(bRiding ? -6. : 8., 0, (Style ? 70. : 64.) - (bRiding ? 4. : 0.)) : FVector(0, 0, 24));
        Arm->TargetArmLength = bEyesOnly ? 0.f : (bRiding ? 495.f : 410.f);
    }
    Eyes->SetFieldOfView(bPortrait ? 51.f : bEyesOnly ? (bWide ? 106.f : 87.f) : (bWide ? 98.f : 74.f));
    Body->SetVisibility(!bEyesOnly || bRiding);
    for (int32 J = 0; J < Joints.Num(); ++J)
        Joints[J]->SetVisibility(J / 9 == Style && (!bEyesOnly || (bRiding && (J % 9 == 3 || J % 9 == 4))));
    Cycle->SetVisibility(bRiding, true);
}

void ACampusWalker::Travel(int32 Index)
{
    if (!Route || !Route->Stops.IsValidIndex(Index) || !Controller) return;
    HomeIndex = Index;
    const FCampusStop& Stop = Route->Stops[Index];
    PedalSpeed = 0;
    StopJumping();
    GetCharacterMovement()->StopMovementImmediately();
    SetActorLocationAndRotation(Stop.Spawn, FRotator(0, Stop.Yaw, 0), false,
        nullptr, ETeleportType::TeleportPhysics);
    Controller->SetControlRotation(FRotator(bEyesOnly ? -4. : -10., Stop.Yaw, 0));
    GetCharacterMovement()->SetMovementMode(MOVE_Falling);
    NotifyPlayer(Stop.DisplayName);
    FindStops();
}

void ACampusWalker::FindStops()
{
    NearIndex = NextIndex = INDEX_NONE;
    double Range = StampRange;
    double Best = TNumericLimits<double>::Max();
    for (int32 I = 0; I < Route->Stops.Num(); ++I)
    {
        const FCampusStop& Stop = Route->Stops[I];
        if (Stop.Site != Route->Stops[HomeIndex].Site) continue;
        const double D = FVector::Dist2D(GetActorLocation(), Stop.Marker);
        if (D <= Range)
        {
            Range = D;
            NearIndex = I;
        }
        if (D < Best && !Passport->Stamps.Contains(Stop.Id()))
        {
            Best = D;
            NextIndex = I;
        }
    }
}

int32 ACampusWalker::StampCount() const
{
    int32 Total = 0;
    for (const FCampusStop& S : Route->Stops)
        if (Passport->Stamps.Contains(S.Id())) ++Total;
    return Total;
}

void ACampusWalker::NotifyPlayer(const FString& Message)
{
    Notice = Message;
    Remaining = 2.6f;
}

void ACampusWalker::Stamp()
{
    if (NearIndex == INDEX_NONE)
    {
        NotifyPlayer(TEXT("靠近地标 8 米内即可打卡"));
        return;
    }
    const FCampusStop& Stop = Route->Stops[NearIndex];
    if (Passport->Stamps.Contains(Stop.Id()))
    {
        NotifyPlayer(TEXT("已打卡   /   ") + Stop.DisplayName);
        return;
    }
    Passport->Stamps.Add(Stop.Id());
    const bool bSaved = UGameplayStatics::SaveGameToSlot(Passport, PassportSlot, 0);
    NotifyPlayer(bSaved ? TEXT("已收集   /   ") + Stop.DisplayName : FString(TEXT("本次印记未能写入磁盘")));
    FindStops();
}

#if !UE_BUILD_SHIPPING
// -game -LibraryCheck [-CampusShots]. Drive the normal W input and character
// physics continuously from stop 5, downstairs to 1F, then up to 8F. Only
// after the walk, test instant transfers and drive the lift via key inputs.
void ACampusWalker::WalkLibrary(FKey& Input, bool& Walk)
{
    if (Introduction)
    {
        StudentNameBox->SetText(FText::FromString(TEXT("图书馆巡查")));
        EnterCampus(0);
        bEyesOnly = true;
        SetView();
        Input = EKeys::Five;
        return;
    }
    static const TArray<FVector> Waypoints = [] {
        TArray<FVector> Points;
        auto Add = [&](double East, double South, double Feet)
        {
            Points.Emplace((600.-South)*100., (East-400.)*100., Feet+94.);
        };
        Add(295.,383.,18.); Add(274.,383.,530.); Add(265.,383.,530.);
        Add(237.2,383.,530.); Add(237.2,376.2,530.);
        Add(227.9,376.2,274.); Add(227.9,373.4,274.); Add(237.2,373.4,18.);
        for (int32 I=1; I<8; ++I)
        {
            const double Mid = (LibraryLevels[I]+LibraryLevels[I-1])*.5;
            Add(227.9,373.4,Mid); Add(227.9,376.2,Mid); Add(237.2,376.2,LibraryLevels[I]);
            if (I<7) Add(237.2,373.4,LibraryLevels[I]);
        }
        return Points;
    }();
    auto Shot = [this](const TCHAR* Label)
    {
        if (FParse::Param(FCommandLine::Get(), TEXT("CampusShots")))
            FScreenshotRequest::RequestScreenshot(FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Screenshots"),
                FString::Printf(TEXT("Library-%s-%02d.png"),Label,LibraryStep)),false,false);
    };
    auto Fail = [this](const TCHAR* Context)
    {
        UE_LOG(LogTemp,Error,TEXT("LibraryCheck failed %s step=%d position=%s"),
            Context,LibraryStep,*GetActorLocation().ToString());
        FPlatformMisc::RequestExit(false);
    };
    ++LibraryFrames;
    if (Waypoints.IsValidIndex(LibraryStep))
    {
        const FVector Delta = Waypoints[LibraryStep]-GetActorLocation();
        if (LibraryFrames > 1600) { Fail(TEXT("blocked")); return; }
        if (Delta.Size2D() > 17.)
        {
            Controller->SetControlRotation(FRotator(-5.,Delta.Rotation().Yaw,0.));
            Walk = true;
        }
        else if (GetCharacterMovement()->IsMovingOnGround() && GetVelocity().Size2D() < 1.)
        {
            if (FMath::Abs(Delta.Z) > 5.) { Fail(TEXT("floor")); return; }
            UE_LOG(LogTemp,Display,TEXT("LibraryCheck waypoint=%d feet=%.1f"),LibraryStep,GetActorLocation().Z-94.);
            if (LibraryStep < 9 || LibraryStep == Waypoints.Num()-1) Shot(TEXT("Walk"));
            ++LibraryStep;
            LibraryFrames = 0;
        }
        return;
    }
    const int32 Level = LibraryStep-Waypoints.Num()+1;
    if (Level > 8)
    {
        // After using the instant guide, summon the car from 2F to 8F,
        // physically board, descend to 1F, exit, board and ascend to 5F.
        if (!Cabin || LibraryFrames > 1600) { Fail(TEXT("car timeout")); return; }
        auto Next = [this]()
        {
            UE_LOG(LogTemp,Display,TEXT("LibraryCheck carStep=%d Z=%.1f passenger=%d"),
                LiftTest,GetActorLocation().Z,int32(bPassenger));
            ++LiftTest;
            ++LibraryStep;
            LibraryFrames=0;
        };
        auto Reach = [this,&Walk,&Next](double East, double South)
        {
            const FVector D = FVector((600.-South)*100.,(East-400.)*100.,GetActorLocation().Z)-GetActorLocation();
            if (D.Size2D()>15.)
            {
                Controller->SetControlRotation(FRotator(-4.,D.Rotation().Yaw,0.));
                Walk=true;
            }
            else if (GetVelocity().Size2D() < 1. && GetCharacterMovement()->IsMovingOnGround()) Next();
        };
        const int32 Goal = LiftTest < 8 ? 1 : 5;
        switch (LiftTest)
        {
            case 0: Reach(234.38,390.18); break;
            case 1:
                if (!NearLift() || LiftLevel!=2) { Fail(TEXT("landing")); return; }
                Controller->SetControlRotation(FRotator(-3.,180.,0.));
                Input=EKeys::E; Next(); break;
            case 2:
                if (LiftLevel==8 && LiftPhase==ELiftPhase::Idle && DoorOpen==1.)
                { Shot(TEXT("CarDoor")); Next(); }
                break;
            case 3: case 8: Reach(234.38,392.97); break;
            case 4: case 9:
                if (!InCabin()) { Fail(TEXT("boarding")); return; }
                if (LibraryFrames==2) Shot(TEXT("Cabin"));
                if (LibraryFrames>=4) { Input=EKeys::E; Next(); }
                break;
            case 5: case 10:
                if (!bLiftMenu) { Fail(TEXT("select floor")); return; }
                if (LibraryFrames==2) Shot(TEXT("Controls"));
                if (LibraryFrames>=5)
                {
                    Controller->SetControlRotation(FRotator(-3.,0.,0.));
                    Input=FloorKeys()[Goal-1]; LiftSamples=0; Next();
                }
                break;
            case 6: case 11:
                if (LiftPhase==ELiftPhase::Moving)
                {
                    if (!bPassenger || DoorOpen>0. || FMath::Abs(GetActorLocation().Z-LiftZ-94.5)>1.)
                    { Fail(TEXT("ride")); return; }
                    if (++LiftSamples==20) Shot(TEXT("Riding"));
                }
                if (LiftPhase==ELiftPhase::Idle && LiftLevel==Goal)
                {
                    if (bPassenger || LiftSamples<20 || DoorOpen<1. || LibraryFloor()!=Goal)
                    { Fail(TEXT("arrival")); return; }
                    Shot(TEXT("Arrive")); Next();
                }
                break;
            case 7: case 12: Reach(234.38,390.18); break;
            default:
                if (!NearLift() || InCabin() || LibraryFloor()!=5) { Fail(TEXT("exit")); return; }
                UE_LOG(LogTemp,Display,TEXT("LibraryCheck passed route=%d shortcuts=8 rides=2"),Waypoints.Num());
                FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (LibraryFrames == 1) Input = EKeys::L;
    if (LibraryFrames == 4) Input = FloorKeys()[Level-1];
    if (LibraryFrames >= 18)
    {
        if (bLibraryMenu || LibraryFloor() != Level || !GetCharacterMovement()->IsMovingOnGround()
            || FMath::Abs(GetActorLocation().Y + 16355.) > 5.)
        { Fail(TEXT("lift")); return; }
        Shot(TEXT("Lift"));
        ++LibraryStep;
        LibraryFrames = 0;
    }
}
#endif

void ACampusWalker::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    auto* PC = Cast<APlayerController>(Controller);
    if (!PC || !Passport || !Route || Route->Stops.IsEmpty()) return;
    TickLift(DeltaSeconds);
    if (!bPlaced)
    {
        bPlaced = true;
        Travel(0);
        Welcome();
    }
    Remaining -= DeltaSeconds;
    bool bCheck = false, bCheckWalk = false;
    FKey TestKey;
#if !UE_BUILD_SHIPPING
    // Exercise the normal gameplay code without changing progress on disk.
    if (LibraryStep >= 0)
    {
        bCheck = true;
        WalkLibrary(TestKey, bCheckWalk);
    }
    if (TestFrame >= 0)
    {
        bCheck = true;
        ++TestFrame;
        if (TestFrame == 22 && Introduction)
        {
            Style = 1;
            SetView();
            StudentNameBox->SetText(FText::FromString(TEXT("小石")));
        }
        if (TestFrame == 32 && Introduction)
        {
            Style = 0;
            if (const auto Start = EnterButton.Pin(); Start && Start->IsEnabled())
                Start->SimulateClick();
            UE_LOG(LogTemp,Display,TEXT("Welcome click accepted=%d"),int32(!Introduction));
        }
        if (TestFrame == 65) TestKey = EKeys::G;
        if (TestFrame == 135) TestKey = EKeys::G;
        if (TestFrame == 362) TestKey = EKeys::M;
        if (TestFrame == 399 && bAtlas)
        {
            int32 Tested = 0;
            const int32 Original = HomeIndex;
            for(int32 I=0; I<Route->Stops.Num(); ++I)
            {
                HomeIndex = I;
                if (JumpToGround(Route->Stops[I].Spawn)) ++Tested;
            }
            UE_LOG(LogTemp,Display,TEXT("Ground travel valid %d / %d"),Tested,Route->Stops.Num());
            HomeIndex = Original;
            JumpToGround(Route->Stops[Original].Spawn);
            ShowAtlas(false);
        }
        if (TestFrame == 95 || TestFrame == 157) TestKey = EKeys::V;
        if (TestFrame == 160) TestKey = EKeys::C;
        if (TestFrame == 166 || TestFrame == 264) TestKey = EKeys::B;
        if (TestFrame == 275) TestKey = EKeys::N;
        if (TestFrame == 348) TestKey = EKeys::Two;
        if (TestFrame == 443 || TestFrame == 542) TestKey = EKeys::F;
        if (TestFrame == 487) TestKey = EKeys::C;
        if (TestFrame == 552) TestKey = EKeys::Seven;
        if (TestFrame == 600)
        {
            const FVector Gate = GetActorLocation();
            const bool bGate = FMath::Abs(Gate.X + 51800.) < 50. &&
                FMath::Abs(Gate.Y - 1000.) < 50. && GetCharacterMovement()->IsMovingOnGround();
            UE_LOG(LogTemp, Display, TEXT("CampusCheck southGate=%d x=%.1f y=%.1f z=%.1f"),
                int32(bGate), Gate.X, Gate.Y, Gate.Z);
        }
        // Stay on the checked surface until the second bike portrait is complete.
        if (TestFrame == 692) TestKey = EKeys::R;
        if (TestFrame == 615) TestKey = EKeys::B;
        if (TestFrame == 620) TestKey = EKeys::F;
        bCheckWalk = (TestFrame > 62 && TestFrame < 95) || (TestFrame > 168 && TestFrame < 250);
        if (TestFrame == 40 || TestFrame == 27 || TestFrame == 385 || TestFrame == 82 || TestFrame == 186 || TestFrame == 213 || TestFrame == 60 || TestFrame == 129 || TestFrame == 230 || TestFrame == 340 || TestFrame == 419 ||
            TestFrame == 477 || TestFrame == 530 || TestFrame == 600 || TestFrame == 685)
        {
            UE_LOG(LogTemp, Display, TEXT("CampusCheck frame=%d site=%s stop=%d style=%d bike=%d first=%d ground=%d z=%.2f speed=%.1f"),
                TestFrame, *Route->Stops[HomeIndex].Site, HomeIndex, Style, int32(bRiding), int32(bEyesOnly),
                int32(GetCharacterMovement()->IsMovingOnGround()), GetActorLocation().Z, GetVelocity().Size2D());
            if (FParse::Param(FCommandLine::Get(), TEXT("CampusShots")))
            {
                const FString File = FString::Printf(TEXT("Walk-%03d.png"), TestFrame);
                FScreenshotRequest::RequestScreenshot(FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Screenshots"),File), TestFrame == 27, false);
            }
        }
        if (TestFrame == 704) FPlatformMisc::RequestExit(false);
    }
#endif
    auto Pressed = [PC,bCheck,TestKey](const FKey& Key) { return bCheck ? Key == TestKey : PC->WasInputKeyJustPressed(Key); };
    auto Held = [PC,bCheck,bCheckWalk](const FKey& Key) { return bCheck ? bCheckWalk && Key == EKeys::W : PC->IsInputKeyDown(Key); };
    if (Introduction) { Pose(DeltaSeconds); return; }
    if (bPassenger)
    {
        // Keep head tracking and view selection live while moving. A normal
        // transfer or jump here would detach the character in the shaft.
        float X=0,Y=0;
        PC->GetInputMouseDelta(X,Y);
        FRotator R=PC->GetControlRotation().GetNormalized();
        R.Yaw=FRotator::NormalizeAxis(R.Yaw+X*.17);
        R.Pitch=FMath::Clamp(R.Pitch+Y*.17,-68.,72.);
        PC->SetControlRotation(R);
        if (Pressed(EKeys::V)) { bEyesOnly=!bEyesOnly; SetView(); }
        Pose(DeltaSeconds);
        return;
    }
    if (bLiftMenu)
    {
        if (!InCabin() || Pressed(EKeys::Escape) || Pressed(EKeys::E))
            bLiftMenu = false;
        else for (int32 I=0; I<int32(UE_ARRAY_COUNT(LibraryLevels)); ++I)
            if (Pressed(FloorKeys()[I]))
            {
                bLiftMenu = false;
                DispatchLift(I+1,true);
                break;
            }
        Pose(DeltaSeconds);
        return;
    }
    const bool bInLibrary = LibraryFloor() != 0;
    if (bInLibrary && bRiding)
    {
        bRiding = false;
        PedalSpeed = 0;
        GetCharacterMovement()->StopMovementImmediately();
        SetView();
        NotifyPlayer(TEXT("已收车，馆内请步行"));
    }
    if (bLibraryMenu)
    {
        if (!bInLibrary || Pressed(EKeys::L) || Pressed(EKeys::Escape))
            bLibraryMenu = false;
        else if (Pressed(EKeys::Zero))
        {
            bLibraryMenu = false;
            Travel(4);
        }
        else for (int32 I=0; I<int32(UE_ARRAY_COUNT(LibraryLevels)); ++I)
            if (Pressed(FloorKeys()[I]))
            {
                bLibraryMenu = false;
                if (!LibraryShortcut(I+1)) NotifyPlayer(TEXT("该楼层电梯厅暂不可用"));
                break;
            }
        Pose(DeltaSeconds);
        return;
    }
    if (bInLibrary && !bPortrait && !bAtlas && Pressed(EKeys::L))
    {
        GetCharacterMovement()->StopMovementImmediately();
        bLibraryMenu = true;
        return;
    }
    if (bAtlas)
    {
        if (Pressed(EKeys::Escape) || Pressed(EKeys::M) || Pressed(EKeys::T) || Pressed(EKeys::RightMouseButton))
        { ShowAtlas(false); return; }
        if (Pressed(EKeys::N))
        {
            Travel(Route->Stops[HomeIndex].Site == TEXT("s") ? 6 : 0);
            ShowAtlas(true); return;
        }
        const double Scroll = PC->GetInputAnalogKeyState(EKeys::MouseWheelAxis);
        AtlasZoom = FMath::Clamp(AtlasZoom*FMath::Pow(1.35, Scroll),1.,9.);
        const FVector Pan(double(Held(EKeys::W))-double(Held(EKeys::S)),double(Held(EKeys::D))-double(Held(EKeys::A)),0.);
        AtlasCenter += Pan * (DeltaSeconds*32000./AtlasZoom);
        const bool bSouth = Route->Stops[HomeIndex].Site == TEXT("s");
        AtlasCenter.X = FMath::Clamp(AtlasCenter.X,bSouth ? -55000. : 156900.,bSouth ? 54900. : 206900.);
        AtlasCenter.Y = FMath::Clamp(AtlasCenter.Y,bSouth ? -34400. : 25470.,bSouth ? 34800. : 80470.);
        FrameAtlas();
        if (Pressed(EKeys::LeftMouseButton))
        {
            FVector P,D;
            if (PC->DeprojectMousePositionToWorld(P,D) && D.Z < -.01 && JumpToGround(P-D*(P.Z/D.Z)))
                ShowAtlas(false);
            else NotifyPlayer(TEXT("请选择空地"));
        }
        return;
    }
    if (!bPortrait && (Pressed(EKeys::M) || Pressed(EKeys::T))) { ShowAtlas(true); return; }
    if (Pressed(EKeys::G))
    {
        bWide = !bWide;
        SetView();
        NotifyPlayer(bWide ? TEXT("已切换到广角") : TEXT("已切换到标准视角"));
    }
    if (Pressed(EKeys::Escape))
    {
        if (bPortrait) { bPortrait=false; SetView(); }
        else if (GetWorld()->IsGameWorld() && GetWorld()->WorldType != EWorldType::PIE) FPlatformMisc::RequestExit(false);
        return;
    }
    if (Pressed(EKeys::C))
    {
        Style = 1 - Style;
        SetView();
        if (bTexturedLook[Style])
            NotifyPlayer(Style == 0 ? TEXT("女生   /   红蝴蝶结") : TEXT("男生   /   红领带"));
        else
            NotifyPlayer(Style == 0 ? TEXT("Black hair   /   Cardigan") : TEXT("Silver hair   /   Black shirt"));
    }
    if (Pressed(EKeys::V))
    {
        bPortrait = false;
        bEyesOnly = !bEyesOnly;
        SetView();
    }
    if (Pressed(EKeys::F))
    {
        bPortrait = !bPortrait;
        bEyesOnly = false;
        PortraitYaw = bRiding ? -35.f : -5.f;
        PortraitPitch = bRiding ? -9.f : -2.f;
        if (bPortrait)
        {
            GetCharacterMovement()->StopMovementImmediately();
            PedalSpeed = 0.f;
        }
        SetView();
    }
    if (bPortrait)
    {
        float X = 0, Y = 0;
        PC->GetInputMouseDelta(X,Y);
        PortraitYaw = FRotator::NormalizeAxis(PortraitYaw + X * .24f);
        PortraitPitch = FMath::Clamp(PortraitPitch + Y * .2f, -42.f, 4.f);
        Arm->SetRelativeRotation(FRotator(PortraitPitch, PortraitYaw, 0.f));
        Pose(DeltaSeconds);
        return;
    }
    if (!bInLibrary && Pressed(EKeys::B) && GetCharacterMovement()->IsMovingOnGround())
    {
        bRiding = !bRiding;
        if (bEyesOnly) { auto View = PC->GetControlRotation(); View.Pitch = bRiding ? -11.f : -3.f; PC->SetControlRotation(View); }
        PedalSpeed = 0;
        SetView();
        NotifyPlayer(bRiding ? TEXT("骑行中   /   A 和 D 转向") : TEXT("自行车已收回"));
    }
    if (Pressed(EKeys::R) || GetActorLocation().Z < -400.)
    {
        bRiding = false;
        SetView();
        Travel(0);
    }
    if (Pressed(EKeys::N))
    {
        for (int32 I = 0; I < Route->Stops.Num(); ++I)
        {
            if (Route->Stops[I].Site == Route->Stops[HomeIndex].Site) continue;
            Travel(I);
            break;
        }
    }
    if (Pressed(EKeys::Seven) && Route->Stops.IsValidIndex(0))
    {
        // Enter from Xueyuan Road facing north. Keep the twelve stamp IDs stable.
        const int32 Previous = HomeIndex;
        HomeIndex = 0;
        if (JumpToGround(FVector(-51800., 1000., 0.)))
        {
            SetActorRotation(FRotator::ZeroRotator);
            PC->SetControlRotation(FRotator(bEyesOnly ? -3. : -7., 0., 0.));
            NotifyPlayer(TEXT("南门 · 学苑路"));
        }
        else
        {
            HomeIndex = Previous;
            NotifyPlayer(TEXT("南门落点不可用，请在地图上选择空地"));
        }
    }
    static const FKey Keys[] = {EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six};
    int32 K = 0;
    for (int32 I = 0; I < Route->Stops.Num() && K < 6; ++I)
    {
        if (Route->Stops[I].Site != Route->Stops[HomeIndex].Site) continue;
        if (Pressed(Keys[K++])) Travel(I);
    }
    const float Forward = float(Held(EKeys::W)) - float(Held(EKeys::S));
    const float Right = float(Held(EKeys::D)) - float(Held(EKeys::A));
    const bool bSprint = Held(EKeys::LeftShift) || Held(EKeys::RightShift);
    float DX = 0, DY = 0;
    PC->GetInputMouseDelta(DX, DY);
    FRotator Look = PC->GetControlRotation().GetNormalized();
    Look.Yaw += DX * .17f;
    Look.Pitch = FMath::Clamp(Look.Pitch + DY * .17, -68., 72.);
    if (bRiding) Look.Yaw += Right * DeltaSeconds * 85.f;
    Look.Yaw = FRotator::NormalizeAxis(Look.Yaw);
    PC->SetControlRotation(Look);
    const FRotator Heading(0, Look.Yaw, 0);
    if (bRiding)
    {
        const bool bBrake = Held(EKeys::SpaceBar);
        const float Desired = bBrake ? 0.f : Forward * (Forward < 0 ? 255.f : bSprint ? 1700.f : 1200.f);
        PedalSpeed = FMath::FInterpConstantTo(PedalSpeed, Desired, DeltaSeconds, bBrake ? 1800.f : Forward == 0 ? 415.f : 760.f);
        GetCharacterMovement()->MaxWalkSpeed = FMath::Max(1.f, FMath::Abs(PedalSpeed));
        if (FMath::Abs(PedalSpeed) > 1.f) AddMovementInput(Heading.Vector(), FMath::Sign(PedalSpeed));
    }
    else
    {
        GetCharacterMovement()->MaxWalkSpeed = bSprint ? 455.f : 165.f;
        AddMovementInput(Heading.Vector(), Forward);
        AddMovementInput(Heading.RotateVector(FVector::RightVector), Right);
        if (Pressed(EKeys::SpaceBar)) Jump();
        if (!Held(EKeys::SpaceBar)) StopJumping();
    }
    FindStops();
    if (Pressed(EKeys::E))
    {
        if (NearLift() || InCabin()) InteractLift();
        else Stamp();
    }
    Pose(DeltaSeconds);
}
