#include "CampusWalk.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "GameFramework/PlayerController.h"

void ACampusHUD::DrawHUD()
{
    Super::DrawHUD();
    APlayerController* PC = GetOwningPlayerController();
    ACampusWalker* Player = PC ? Cast<ACampusWalker>(PC->GetPawn()) : nullptr;
    if (!Player || !Player->Route || !Canvas || !GEngine) return;

    const float W = Canvas->SizeX;
    const float H = Canvas->SizeY;
    const float S = FMath::Max(.4f, FMath::Min(W/1120.f, H/675.f));
    const float Right = W/S, Bottom = H/S;
    const FLinearColor Panel(.009f,.053f,.048f,.90f), Ink(.96f,.97f,.91f,1.f);
    const FLinearColor Accent(1.f,.29f,.06f,1.f), Sub(.62f,.86f,.79f,1.f);
    auto Rect = [this,S](const FLinearColor& C, float X, float Y, float A, float B)
    {
        DrawRect(C, S*X, S*Y, S*A, S*B);
    };
    auto Label = [this,S](const FString& Value, const FLinearColor& C, float X, float Y, float Scale = 1.f)
    {
        DrawText(Value, C, X*S, Y*S, GEngine->GetMediumFont(), S*Scale, false);
    };
    auto Center = [this,S](const FString& Value, const FLinearColor& C, float X, float Y, float Scale = 1.f)
    {
        float A = 0, B = 0;
        GetTextSize(Value, A, B, GEngine->GetMediumFont(), S*Scale);
        DrawText(Value, C, X*S - A*.5f, Y*S, GEngine->GetMediumFont(), S*Scale, false);
    };

    const auto& Stops = Player->Route->Stops;
    if (!Player->Route->Problem.IsEmpty())
    {
        Rect(Panel, 16, 18, 720, 72);
        Label(TEXT("CAMPUS DATA"), Accent, 34, 28);
        Label(Player->Route->Problem, Ink, 34, 51);
        return;
    }
    if (!Player->bPlaced || !Player->Passport || !Stops.IsValidIndex(Player->HomeIndex)) return;
    if (Player->Introduction) return;
    if (Player->bAtlas)
    {
        Rect(Panel,18,16,Right-36,55);
        Center(TEXT("左键传送到空地      滚轮缩放      WASD 移动地图      N 切换校区      M 或右键返回"),
               Ink,Right*.5f,35,1.05f);
        auto Pin = [&](FVector Location, const FString& Value, bool bHere)
        {
            FVector2D Point;
            if (!PC->ProjectWorldLocationToScreen(Location,Point,true)) return;
            float CX = Point.X/S, CY = Point.Y/S;
            if (CX<22 || CY<92 || CX>Right-22 || CY>Bottom-4) return;
            Rect(bHere ? Accent : Panel,CX-13,CY-28,26,24);
            Center(Value,Ink,CX,CY-25);
            Rect(bHere ? Accent : Panel,CX-2,CY-4,4,5);
        };
        int32 Count = 0;
        for (const auto& Way : Stops)
            if (Way.Site == Stops[Player->HomeIndex].Site)
                Pin(Way.Spawn,FString::FromInt(++Count),false);
        Pin(Player->GetActorLocation(),TEXT("*"),true);
        Rect(Panel,18,Bottom-54,Right-36,38);
        const bool bReject = Player->Remaining > 0.f && Player->Notice == TEXT("请选择空地");
        Center(bReject ? TEXT("此位置不可到达，请选择另一片空地") :
               TEXT("上方为北     橙色标出当前位置     数字标出地标     放大地图可以更精确地选点"),
               bReject ? Accent : Sub,Right*.5f,Bottom-44);
        return;
    }
    if (Player->bPortrait)
    {
        Rect(Panel, Right*.5f-228, Bottom-62, 456, 40);
        Center(TEXT("鼠标环绕       C  切换角色       F  返回"), Ink, Right*.5f, Bottom-50, 1.f);
        return;
    }
    const FString Site = Stops[Player->HomeIndex].Site;
    const bool bSouth = Site == TEXT("s");
    const int32 Floor = Player->bPassenger ? Player->DisplayLevel : Player->LibraryFloor();
    static const TCHAR* Collections[] = {TEXT("文化展厅"),TEXT("总服务台"),TEXT("社会科学阅览一区"),TEXT("社会科学阅览二区"),
                                         TEXT("自然科学阅览区"),TEXT("综合借阅一区"),TEXT("综合借阅二区"),TEXT("特色馆藏")};
    if (Player->bLibraryMenu || Player->bLiftMenu)
    {
        const float X = Right*.5f-290.f, Y = Bottom*.5f-207.f;
        Rect(Panel,X,Y,580,414);
        Rect(Accent,X,Y,580,4);
        Label(Player->bLiftMenu ? TEXT("乘客电梯    /    选择楼层") : TEXT("南校区图书馆    /    快速传送"), Ink, X+29,Y+26,1.45f);
        Label(Player->bLiftMenu ? TEXT("按数字键选层，抵达后自动开门。") :
              TEXT("按数字键传送，或在中庭南侧按 E 呼叫电梯。"),Sub,X+30,Y+73);
        for (int32 I=0; I<8; ++I)
        {
            const float U=X+29+(I/4)*270, V=Y+116+(3-I%4)*55;
            const FLinearColor Color = Floor==I+1 ? Accent : Ink;
            Label(FString::Printf(TEXT("[%d]"),I+1),Color,U,V,1.1f);
            Label(Collections[I],Color,U+51,V,1.1f);
        }
        Rect(Sub,X+30,Y+339,520,1);
        Label(Player->bLiftMenu ? TEXT("[E] 或 [Esc] 返回轿厢") : TEXT("[0] 返回广场       [L] 或 [Esc] 关闭导览"),Sub,X+30,Y+366);
        return;
    }
    const int32 Total = Player->StampCount();
    Rect(Panel, 22, 22, 310, 105);
    Rect(Accent, 22, 22, 5, 105);
    Label(FString(bSouth ? TEXT("南校区    /    ") : TEXT("北校区    /    ")) + Player->StudentName, Sub, 41, 35, .95f);
    Label(FString::Printf(TEXT("纸飞机     %02d / %02d"), Total, Stops.Num()), Ink, 41, 55, 1.4f);
    const float BarW = 270.f / Stops.Num();
    for (int32 I = 0; I < Stops.Num(); ++I)
        Rect(Player->Passport->Stamps.Contains(Stops[I].Id()) ? Accent : FLinearColor(.15f,.25f,.21f),
             41 + I*BarW, 99, BarW-3, 6);

    Rect(Panel, Right-256, 22, 234, 81);
    const FString Vehicle = Player->bRiding ? TEXT("骑行") : TEXT("步行");
    Label(Vehicle + (Player->bEyesOnly ? TEXT("    /    第一人称") : TEXT("    /    第三人称")),
          Sub, Right-241, 34, .92f);
    Label(FString::Printf(TEXT("%.1f km/h"), Player->GetVelocity().Size2D()*.036), Ink, Right-241, 57, 1.35f);

    Label(Player->bWide ? TEXT("G 标准") : TEXT("G 广角"),Sub, Right-102,63,.94f);
    // Bicycle action pin. Wheels and tubes use screen-space polylines so
    // the hint is readable across display scales without a font icon.
    const float X0 = Right-238, Y0 = 139;
    Rect(Panel,Right-256,112,234,51);
    auto Tube = [&](float AX,float AY,float BX,float BY) {
        DrawLine((X0+AX)*S,(Y0+AY)*S,(X0+BX)*S,(Y0+BY)*S,Accent,1.9f*S);
    };
    for (float DX : {5.f,35.f})
    {
        for (int32 I=0; I<20; ++I)
        {
            const float A = PI*.1f*I, B = A + PI*.1f;
            Tube(DX+8*FMath::Cos(A),5+8*FMath::Sin(A),DX+8*FMath::Cos(B),5+8*FMath::Sin(B));
        }
    }
    Tube(5,5,15,-6); Tube(15,-6,21,5); Tube(21,5,5,5);
    Tube(15,-6,30,-6); Tube(30,-6,21,5); Tube(35,5,28,-12); Tube(28,-12,34,-12);
    Tube(14,-6,13,-10); Tube(9,-10,16,-10);
    Label(Floor ? TEXT("馆内请步行") : Player->bRiding ? TEXT("[B]   收回自行车") : TEXT("[B]   召唤自行车"), Ink, Right-178,128,1.03f);

    if (Floor)
    {
        Rect(Panel,22,134,310,65);
        Label(Player->bPassenger ? TEXT("乘客电梯") : TEXT("[L]   楼层快速传送"),Sub,41,141,.93f);
        Label(FString::Printf(TEXT("%dF    /    %s"),Floor,Collections[Floor-1]),Ink,41,164,1.12f);
    }
    else if (Stops.IsValidIndex(Player->NextIndex))
    {
        const FCampusStop& Stop = Stops[Player->NextIndex];
        const FVector Delta = Stop.Marker - Player->GetActorLocation();
        const double Yaw = FRotator::NormalizeAxis(Delta.Rotation().Yaw - PC->GetControlRotation().Yaw);
        const TCHAR* Dir = FMath::Abs(Yaw) < 16. ? TEXT("前方") :
                           FMath::Abs(Yaw) > 152. ? TEXT("身后") :
                           Yaw < 0 ? TEXT("左侧") : TEXT("右侧");
        Rect(Panel, 22, 134, 310, 60);
        Label(FString::Printf(TEXT("%s   /   %.0f m"), Dir, Delta.Size2D()*.01), Sub, 41, 141, .86f);
        Label(Stop.DisplayName, Ink, 41, 161, 1.1f);
        FVector2D Point;
        if (PC->ProjectWorldLocationToScreen(Stop.Marker, Point, true))
        {
            const float X = float(Point.X)/S, Y = float(Point.Y)/S;
            if (X > 76 && X < Right-76 && Y > 120 && Y < Bottom-135)
            {
                Rect(Panel, X-35, Y-33, 70, 26);
                Center(FString::Printf(TEXT("%.0f m"), Delta.Size2D()*.01), Ink, X, Y-29, .96f);
                DrawLine(S*(X-8), Y*S, S*X, S*(Y+8), Accent, 4*S);
                DrawLine(S*(X+8), Y*S, S*X, S*(Y+8), Accent, 4*S);
            }
        }
    }
    else
    {
        Rect(Panel, 22, 134, 310, 43);
        Label(Total == Stops.Num() ? TEXT("十二枚印记已集齐！") : TEXT("本校区已完成    [N] 换校区"), Ink, 41, 145);
    }

    FString Prompt=Player->LiftHint();
    if (Prompt.IsEmpty() && Player->Remaining > 0.f)
        Prompt = Player->Notice;
    else if (Prompt.IsEmpty() && Stops.IsValidIndex(Player->NearIndex))
    {
        const auto& Here = Stops[Player->NearIndex];
        Prompt = Player->Passport->Stamps.Contains(Here.Id()) ? TEXT("已打卡   /   ") : TEXT("[E] 打卡   /   ");
        Prompt += Here.DisplayName;
    }
    if (!Prompt.IsEmpty())
    {
        Rect(Panel, 22, Bottom-135, 350, 40);
        Rect(Accent, 22, Bottom-135, 5, 40);
        Label(Prompt, Ink, 41, Bottom-124, 1.04f);
    }
    Rect(Panel, 22, Bottom-83, Right-44, 62);
    if (Player->bPassenger)
    {
        Center(TEXT("乘客电梯    /    鼠标环顾    V 切换视角    到站开门后即可走出轿厢"),Ink,Right*.5f,Bottom-61);
        return;
    }
    Center(Player->bRiding ?
        TEXT("W / S 前进与倒车    A / D 转向    Shift 加速    空格 刹车    M 地图传送    V 切换视角    C 换人    F 人像") :
        TEXT("WASD 行走    鼠标 环顾    Shift 跑步    空格 跳跃    M 地图传送    V 切换视角    C 换人    F 人像"),
        Ink, Right*.5f, Bottom-74);
    Center(TEXT("E  打卡    1-6 地标    7 南门    N 换校区    R 东门    |    Map data (c) OpenStreetMap contributors"),
           Sub, Right*.5f, Bottom-48, .9f);
}
