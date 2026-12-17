using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

public static class RaldiBuild
{
    public static void PerformBuild()
    {
        try
        {
            var scenes = EditorBuildSettings.scenes
                .Where(s => s.enabled)
                .Select(s => s.path)
                .ToArray();

            Debug.Log("[RaldiBuild] enabled scenes: " + scenes.Length);
            if (scenes.Length == 0)
                throw new Exception("[RaldiBuild] no enabled scenes in EditorBuildSettings");

            EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Android, BuildTarget.Android);
            EditorUserBuildSettings.buildAppBundle = false;
            EditorUserBuildSettings.androidBuildSystem = AndroidBuildSystem.Gradle;
            EditorUserBuildSettings.exportAsGoogleAndroidProject = false;

            PlayerSettings.SetScriptingBackend(BuildTargetGroup.Android, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            PlayerSettings.Android.minSdkVersion = AndroidSdkVersions.AndroidApiLevel24;
            PlayerSettings.Android.targetSdkVersion = AndroidSdkVersions.AndroidApiLevelAuto;
            PlayerSettings.bundleVersion = "1.8";
            PlayerSettings.Android.bundleVersionCode = 18;
            PlayerSettings.SetApplicationIdentifier(BuildTargetGroup.Android, "com.narezany.raldimodded");

            var projectRoot = Directory.GetParent(Application.dataPath).FullName;
            var outDir = Path.Combine(projectRoot, "build", "Android");
            Directory.CreateDirectory(outDir);
            var apk = Path.Combine(outDir, "RaldiModded18.apk");
            if (File.Exists(apk)) File.Delete(apk);

            Debug.Log("[RaldiBuild] output: " + apk);

            var options = new BuildPlayerOptions
            {
                scenes = scenes,
                locationPathName = apk,
                target = BuildTarget.Android,
                targetGroup = BuildTargetGroup.Android,
                options = BuildOptions.None,
            };

            var report = BuildPipeline.BuildPlayer(options);
            var summary = report.summary;

            Debug.Log("[RaldiBuild] result=" + summary.result +
                      " errors=" + summary.totalErrors +
                      " warnings=" + summary.totalWarnings +
                      " size=" + summary.totalSize +
                      " time=" + summary.totalTime);

            if (summary.result != BuildResult.Succeeded)
            {
                Debug.LogError("[RaldiBuild] build did not succeed");
                EditorApplication.Exit(1);
                return;
            }

            EditorApplication.Exit(0);
        }
        catch (Exception e)
        {
            Debug.LogException(e);
            EditorApplication.Exit(2);
        }
    }
}
