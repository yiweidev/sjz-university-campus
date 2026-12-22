using UnrealBuildTool;

public class CampusWalkTarget : TargetRules
{
    public CampusWalkTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("CampusWalk");
    }
}
