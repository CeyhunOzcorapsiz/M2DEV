#if UNITY_EDITOR
using System;
using System.IO;
using System.Linq;
using Rokin2.TechnicalSlice;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Rokin2.Editor
{
    public static class PcSliceBuild
    {
        public const string Feature = "ENABLE_UNITY_TECHNICAL_SLICE";
        public const string ScenePath = "Assets/Generated/TechnicalSlice.unity";
        [MenuItem("Rokin2/Prepare PC Slice")]
        public static void Prepare()
        {
            var symbols = PlayerSettings.GetScriptingDefineSymbols(NamedBuildTarget.Standalone).Split(';');
            if (!symbols.Contains(Feature)) PlayerSettings.SetScriptingDefineSymbols(NamedBuildTarget.Standalone,
                string.Join(";", symbols.Where(x => !string.IsNullOrWhiteSpace(x)).Append(Feature)));
            Directory.CreateDirectory("Assets/Generated"); AssetDatabase.Refresh();
            // The package itself uses this serialized property for active input handling.
            var settings = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset")[0]);
            var input = settings.FindProperty("activeInputHandler");
            if (input == null) throw new BuildFailedException("Unity activeInputHandler setting unavailable");
            input.intValue = 1; settings.ApplyModifiedPropertiesWithoutUndo();
            PlayerSettings.companyName = "Rokin2"; PlayerSettings.productName = "Rokin2 PC Technical Slice";
            PlayerSettings.colorSpace = ColorSpace.Linear;
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Standalone, ScriptingImplementation.Mono2x);
            var renderer = AssetDatabase.LoadAssetAtPath<UniversalRendererData>("Assets/Generated/SliceRenderer.asset");
            if (renderer == null) { renderer = ScriptableObject.CreateInstance<UniversalRendererData>(); AssetDatabase.CreateAsset(renderer, "Assets/Generated/SliceRenderer.asset"); }
            var pipeline = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Generated/SlicePipeline.asset");
            if (pipeline == null) { pipeline = UniversalRenderPipelineAsset.Create(renderer); AssetDatabase.CreateAsset(pipeline, "Assets/Generated/SlicePipeline.asset"); }
            GraphicsSettings.defaultRenderPipeline = pipeline; QualitySettings.renderPipeline = pipeline;
            var shader = Shader.Find("Universal Render Pipeline/Lit");
            if (shader == null) throw new BuildFailedException("URP Lit shader unavailable");
            Material MaterialAt(string path) {
                var material = AssetDatabase.LoadAssetAtPath<Material>(path);
                if (material == null) { material = new Material(shader); AssetDatabase.CreateAsset(material, path); }
                return material;
            }
            var scene = EditorSceneManager.OpenScene("Assets/TechnicalSlice/Scenes/TechnicalSlice.unity", OpenSceneMode.Single);
            var bootstrap = UnityEngine.Object.FindFirstObjectByType<TechnicalSliceBootstrap>();
            if (bootstrap == null) throw new BuildFailedException("Scene bootstrap missing");
            bootstrap.SurfaceMaterial = MaterialAt("Assets/Generated/Surface.mat"); bootstrap.ActorMaterial = MaterialAt("Assets/Generated/Actor.mat");
            EditorSceneManager.MarkSceneDirty(scene); EditorSceneManager.SaveScene(scene, ScenePath);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
            AssetDatabase.SaveAssets();
        }

        public static void BuildWindows()
        {
            Prepare();
            const string plugin = "Assets/Plugins/x86_64/rokin2_crypto.dll";
            if (!File.Exists(plugin)) throw new BuildFailedException("Build/copy production crypto plugin (fixture OFF) first");
            var importer = AssetImporter.GetAtPath(plugin) as PluginImporter;
            if (importer == null) throw new BuildFailedException("Native plugin importer missing");
            importer.SetCompatibleWithAnyPlatform(false); importer.SetCompatibleWithEditor(true);
            importer.SetEditorData("CPU", "x86_64"); importer.SetEditorData("OS", "Windows");
            importer.SetCompatibleWithPlatform(BuildTarget.StandaloneWindows64, true); importer.SaveAndReimport();
            string output = Path.GetFullPath(Path.Combine(Application.dataPath, "../../build/unity-pc/Rokin2.exe"));
            Directory.CreateDirectory(Path.GetDirectoryName(output));
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions {
                scenes = new[] { ScenePath }, locationPathName = output, target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.Development, extraScriptingDefines = new[] { Feature }
            });
            File.WriteAllText(Path.Combine(Path.GetDirectoryName(output), "build-result.txt"),
                $"Result={report.summary.result}\nErrors={report.summary.totalErrors}\nWarnings={report.summary.totalWarnings}\nUnity={Application.unityVersion}\n");
            if (report.summary.result != BuildResult.Succeeded) throw new BuildFailedException("Windows player build failed");
        }
    }
}
#endif
