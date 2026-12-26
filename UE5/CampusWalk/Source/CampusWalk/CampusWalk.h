#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "GameFramework/SaveGame.h"
#include "CampusWalk.generated.h"

class UCameraComponent;
class ACameraActor;
class SWidget;
class SButton;
class SEditableTextBox;
class UProceduralMeshComponent;
class UMaterialInterface;
class UMaterialInstanceDynamic;
class USpringArmComponent;
class UStaticMesh;
class UStaticMeshComponent;
struct FCampusSkin;
struct FKey;

namespace CampusLibrary
{
    inline constexpr double LibraryLevels[] = {18., 530., 980., 1430., 1880., 2330., 2780., 3230.};
}

struct FCampusStop
{
    FString Site;
    FString Title;
    FString DisplayName;
    FVector Marker;
    FVector Spawn;
    float Yaw = 0;
    FString Id() const { return Site + TEXT("/") + Title; }
};

UCLASS()
class UCampusPassport : public USaveGame
{
    GENERATED_BODY()
public:
    UPROPERTY(SaveGame)
    TArray<FString> Stamps;
};

UCLASS()
class ACampusScene : public AActor
{
    GENERATED_BODY()
public:
    ACampusScene();
    bool ReadGeometry();
    UMaterialInterface* Swatch(uint32 RGB);
    bool HasLiftShaft() const { return bLiftShaft; }
    UMaterialInterface* LiftLight() const { return LampMaterial; }

private:
    bool bLiftShaft = false;
    UPROPERTY()
    TObjectPtr<UMaterialInterface> LampMaterial;
    UPROPERTY()
    TObjectPtr<UMaterialInterface> Paint;
    UPROPERTY()
    TObjectPtr<UMaterialInterface> Finish;
    UPROPERTY()
    TObjectPtr<UMaterialInterface> Diffuser;
    UPROPERTY()
    TMap<uint32, TObjectPtr<UMaterialInstanceDynamic>> Swatches;
};

UCLASS()
class ACampusGameMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ACampusGameMode();
    virtual void StartPlay() override;
    virtual AActor* ChoosePlayerStart_Implementation(AController* Player) override;

    UPROPERTY()
    TObjectPtr<ACampusScene> Campus;
    TArray<FCampusStop> Stops;
    FString Problem;
};

UCLASS()
class ACampusWalker : public ACharacter
{
    GENERATED_BODY()
public:
    ACampusWalker();
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    virtual void Tick(float DeltaSeconds) override;

private:
    friend class ACampusHUD;
    void SetView();
    void Welcome();
    void EnterCampus(int32 ChosenStyle);
    void ShowAtlas(bool bOpen);
    void FrameAtlas();
    bool JumpToGround(FVector Point);
    int32 LibraryFloor() const;
    bool LibraryShortcut(int32 Level);
    bool bLibraryMenu = false;
    enum class ELiftPhase : uint8 { Idle, Closing, Moving, Opening };
    void BuildLift();
    void TickLift(float Delta);
    void SetLiftDoors(double Amount);
    void UpdateLiftDisplay();
    void DispatchLift(int32 Level, bool bRide);
    bool NearLift() const;
    bool InCabin() const;
    void InteractLift();
    FString LiftHint() const;
    UPROPERTY()
    TObjectPtr<USceneComponent> Cabin;
    UPROPERTY()
    TArray<TObjectPtr<UStaticMeshComponent>> LandingDoors;
    UPROPERTY()
    TArray<TObjectPtr<UStaticMeshComponent>> CarDoors;
    UPROPERTY()
    TArray<TObjectPtr<UStaticMeshComponent>> LiftSegments;
    int32 DisplayLevel = 0;
    ELiftPhase LiftPhase = ELiftPhase::Idle;
    bool bLiftMenu = false;
    bool bPassenger = false;
    int32 LiftLevel = 2;
    int32 LiftGoal = 2;
    double LiftTime = 0., LiftDuration = 0., DoorOpen = 0.;
    double LiftZ = 530.;
    TSharedPtr<SWidget> Introduction;
    TSharedPtr<SEditableTextBox> StudentNameBox;
    TWeakPtr<SButton> EnterButton;
    UPROPERTY()
    TObjectPtr<ACameraActor> AtlasCamera;
    FString StudentName;
    bool bWide = false;
    bool bAtlas = false;
    bool bFirstChoice = false;
    FVector AtlasCenter = FVector::ZeroVector;
    double AtlasZoom = 1.;
    double Gait = 0.;
    double Running = 0.;
    FVector GaitHeading = FVector::ForwardVector;
    void Travel(int32 Index);
    void Stamp();
    void FindStops();
    void NotifyPlayer(const FString& Message);
    bool MakeRider();
    bool ReadLook(int32 LookId, const TCHAR* FileName);
    void MakeCycle();
    void Pose(float Delta);
    int32 StampCount() const;

    UPROPERTY()
    TObjectPtr<UCameraComponent> Eyes;
    UPROPERTY()
    TObjectPtr<USpringArmComponent> Arm;
    UPROPERTY()
    TObjectPtr<ACampusGameMode> Route;
    UPROPERTY()
    TObjectPtr<UCampusPassport> Passport;
    UPROPERTY()
    TObjectPtr<UStaticMesh> BoxMesh;
    UPROPERTY()
    TObjectPtr<UStaticMesh> BallMesh;
    UPROPERTY()
    TObjectPtr<UStaticMesh> PipeMesh;
    UPROPERTY()
    TObjectPtr<UMaterialInterface> AtlasMaterial;
    UPROPERTY()
    TArray<TObjectPtr<UProceduralMeshComponent>> Joints;
    UPROPERTY()
    TArray<TObjectPtr<USceneComponent>> Wheels;
    UPROPERTY()
    TArray<TObjectPtr<UStaticMeshComponent>> Cranks;
    UPROPERTY()
    TArray<TObjectPtr<UStaticMeshComponent>> Pedals;
    UPROPERTY()
    TObjectPtr<USceneComponent> Body;
    UPROPERTY()
    TObjectPtr<USceneComponent> Cycle;

    TSharedPtr<FCampusSkin> Skins[2];
    bool bTexturedLook[2] = {false, false};
    int32 Style = 0;
    double PedalAngle = 0;
    int32 HomeIndex = 0;
    int32 NearIndex = INDEX_NONE;
    int32 NextIndex = INDEX_NONE;
    bool bRiding = false;
    bool bEyesOnly = false;
    bool bPortrait = false;
    float PortraitYaw = 180.f;
    float PortraitPitch = -5.f;
    bool bPlaced = false;
    float PedalSpeed = 0;
    double Stride = 0;
    double Breath = 0;
    double WheelAngle = 0;
    FString Notice;
    float Remaining = 0;
#if !UE_BUILD_SHIPPING
    int32 TestFrame = -1;
    int32 LibraryStep = -1;
    int32 LibraryFrames = 0;
    int32 LiftTest = 0;
    int32 LiftSamples = 0;
    void WalkLibrary(FKey& Input, bool& Walk);
#endif
};

UCLASS()
class ACampusHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};
