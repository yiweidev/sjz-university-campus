"""Create the shared, lit material used by CampusWalk's two avatar atlases.

Run with UnrealEditor-Cmd.exe CampusWalk.uproject -run=pythonscript
-EnablePlugins=PythonScriptPlugin -script="<absolute path to this file>"
-NullRHI -Unattended -NoSplash -NoP4 -CoreLimit=2.
"""
from pathlib import Path
import unreal as ue


def make_uniform():
    directory = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
    expected = Path(__file__).resolve().parents[1] / "UE5" / "CampusWalk"
    assert directory.samefile(expected), "Unexpected project"
    assets = ue.get_editor_subsystem(ue.EditorAssetSubsystem)
    edit = ue.MaterialEditingLibrary
    prop = ue.MaterialProperty
    path = "/Game/Characters"
    name = "M_Uniform"
    asset = path + "/" + name
    if assets.does_asset_exist(asset):
        mat = assets.load_asset(asset)
        if not isinstance(mat, ue.Material) or "SlateUI" not in map(str, edit.get_texture_parameter_names(mat)):
            raise RuntimeError("An unrelated asset already occupies " + asset)
        edit.delete_all_material_expressions(mat)
    else:
        mat = ue.AssetToolsHelpers.get_asset_tools().create_asset(name, path, ue.Material, ue.MaterialFactoryNew())
    assert mat is not None
    mat.set_editor_property("two_sided", True)
    mat.set_editor_property("blend_mode", ue.BlendMode.BLEND_OPAQUE)
    mat.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_DEFAULT_LIT)

    def expr(kind, x, y, **settings):
        node = edit.create_material_expression(mat, kind, x, y)
        assert node, kind
        for setting, value in settings.items():
            node.set_editor_property(setting, value)
        return node

    def output(node, channel):
        assert edit.connect_material_property(node, "", channel), str(channel)

    white = assets.load_asset("/Engine/EngineResources/WhiteSquareTexture")
    assert white, "Engine white texture missing"
    tex = expr(ue.MaterialExpressionTextureSampleParameter2D, -900, -180,
               texture=white, parameter_name="SlateUI")
    # Both pure white shirts and dark pleats occur in the same atlas. Keep a
    # modest diffuse response to sunlight and a little colour in deep shade.
    for y, scale, channel in [(-145, 0.77, prop.MP_BASE_COLOR), (385, 0.115, prop.MP_EMISSIVE_COLOR)]:
        branch = expr(ue.MaterialExpressionMultiply, -345, y, const_b=scale)
        assert edit.connect_material_expressions(tex, "", branch, "A")
        output(branch, channel)
    for y, scalar, channel in [(0, 0.0, prop.MP_METALLIC),
                               (125, 0.22, prop.MP_SPECULAR),
                               (250, 0.72, prop.MP_ROUGHNESS)]:
        output(expr(ue.MaterialExpressionConstant, -345, y, r=scalar), channel)
    # With NullRHI the graph compiles on the first rendered load.
    assert tex.get_editor_property("texture") == white
    assert str(tex.get_editor_property("parameter_name")) == "SlateUI"
    assert assets.save_loaded_asset(mat, only_if_is_dirty=False)
    ue.log("UNIFORM_SAVED " + mat.get_path_name() + " slot=SlateUI lit=1 roughness=0.72 params=" +
           str(list(map(str, edit.get_texture_parameter_names(mat)))))


make_uniform()
