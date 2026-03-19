using UnityEngine;
using UnityEngine.Networking;
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;

/// <summary>
/// Unity script to load and spawn VR rhythm game targets from beat maps.
/// Attach this to a GameObject in your Unity scene.
/// </summary>
public class BeatMapLoader : MonoBehaviour
{
    [Header("Server Configuration")]
    [Tooltip("URL of the beat sync server")]
    public string serverUrl = "http://localhost:8000";

    [Header("Prefabs")]
    [Tooltip("Prefab for hit targets")]
    public GameObject hitTargetPrefab;
    
    [Tooltip("Prefab for hold targets")]
    public GameObject holdTargetPrefab;
    
    [Tooltip("Prefab for dodge obstacles")]
    public GameObject dodgeObstaclePrefab;

    [Header("Audio")]
    [Tooltip("AudioSource to play the song")]
    public AudioSource audioSource;

    [Header("Timing")]
    [Tooltip("How many seconds ahead to spawn targets")]
    public float spawnAheadTime = 2.0f;

    private BeatMap currentBeatMap;
    private bool isPlaying = false;
    private int nextTargetIndex = 0;
    private List<GameObject> spawnedTargets = new List<GameObject>();

    /// <summary>
    /// Load and analyze an audio file from the local filesystem
    /// </summary>
    public void LoadAudioFile(string audioFilePath)
    {
        if (!File.Exists(audioFilePath))
        {
            Debug.LogError($"Audio file not found: {audioFilePath}");
            return;
        }

        StartCoroutine(AnalyzeAudioCoroutine(audioFilePath));
    }

    /// <summary>
    /// Load a pre-generated beat map JSON file
    /// </summary>
    public void LoadBeatMapJson(string jsonPath)
    {
        if (!File.Exists(jsonPath))
        {
            Debug.LogError($"Beat map file not found: {jsonPath}");
            return;
        }

        string json = File.ReadAllText(jsonPath);
        currentBeatMap = JsonUtility.FromJson<BeatMap>(json);
        Debug.Log($"Loaded beat map: {currentBeatMap.metadata.target_count} targets");
    }

    /// <summary>
    /// Start playing the loaded beat map
    /// </summary>
    public void StartPlayback()
    {
        if (currentBeatMap == null)
        {
            Debug.LogError("No beat map loaded!");
            return;
        }

        if (audioSource == null || audioSource.clip == null)
        {
            Debug.LogError("No audio clip assigned!");
            return;
        }

        isPlaying = true;
        nextTargetIndex = 0;
        audioSource.Play();
        StartCoroutine(SpawnTargetsCoroutine());
    }

    /// <summary>
    /// Stop playback and cleanup
    /// </summary>
    public void StopPlayback()
    {
        isPlaying = false;
        audioSource.Stop();
        CleanupTargets();
    }

    private IEnumerator AnalyzeAudioCoroutine(string audioFilePath)
    {
        Debug.Log($"Analyzing audio file: {audioFilePath}");

        // Read file bytes
        byte[] fileData = File.ReadAllBytes(audioFilePath);

        // Create form data
        List<IMultipartFormSection> formData = new List<IMultipartFormSection>();
        formData.Add(new MultipartFormFileSection("file", fileData, Path.GetFileName(audioFilePath), "audio/mpeg"));
        formData.Add(new MultipartFormDataSection("difficulty", "medium"));

        // Send to server
        using (UnityWebRequest www = UnityWebRequest.Post($"{serverUrl}/analyze", formData))
        {
            www.timeout = 60; // Analysis can take a while
            yield return www.SendWebRequest();

            if (www.result != UnityWebRequest.Result.Success)
            {
                Debug.LogError($"Analysis failed: {www.error}");
                yield break;
            }

            // Parse response
            string json = www.downloadHandler.text;
            currentBeatMap = JsonUtility.FromJson<BeatMap>(json);
            Debug.Log($"Analysis complete: {currentBeatMap.metadata.target_count} targets generated");
            Debug.Log($"BPM: {currentBeatMap.metadata.bpm:F1}, Duration: {currentBeatMap.metadata.duration:F1}s");

            // Optionally save to file
            string savePath = Path.Combine(Application.persistentDataPath, "beatmap.json");
            File.WriteAllText(savePath, json);
            Debug.Log($"Beat map saved to: {savePath}");
        }
    }

    private IEnumerator SpawnTargetsCoroutine()
    {
        while (isPlaying && nextTargetIndex < currentBeatMap.targets.Count)
        {
            float currentTime = audioSource.time;
            Target target = currentBeatMap.targets[nextTargetIndex];

            // Spawn target when it's spawnAheadTime seconds away
            if (target.time - currentTime <= spawnAheadTime)
            {
                SpawnTarget(target);
                nextTargetIndex++;
            }

            yield return null; // Check every frame
        }

        // Finished spawning all targets
        if (nextTargetIndex >= currentBeatMap.targets.Count)
        {
            Debug.Log("All targets spawned!");
        }
    }

    private void SpawnTarget(Target target)
    {
        GameObject prefab = target.type switch
        {
            "hit" => hitTargetPrefab,
            "hold" => holdTargetPrefab,
            "dodge" => dodgeObstaclePrefab,
            _ => hitTargetPrefab
        };

        if (prefab == null)
        {
            Debug.LogWarning($"No prefab assigned for target type: {target.type}");
            return;
        }

        // Spawn at position
        Vector3 position = new Vector3(target.position[0], target.position[1], target.position[2]);
        GameObject spawnedTarget = Instantiate(prefab, position, Quaternion.identity);

        // Configure target properties
        var targetComponent = spawnedTarget.GetComponent<VRTarget>();
        if (targetComponent != null)
        {
            targetComponent.hitTime = target.time;
            targetComponent.targetType = target.type;
            targetComponent.requiredHand = target.hand;
            targetComponent.energy = target.energy;
            targetComponent.holdDuration = target.hold_duration ?? 0f;
        }

        spawnedTargets.Add(spawnedTarget);
    }

    private void CleanupTargets()
    {
        foreach (var target in spawnedTargets)
        {
            if (target != null)
            {
                Destroy(target);
            }
        }
        spawnedTargets.Clear();
        nextTargetIndex = 0;
    }

    void OnDestroy()
    {
        StopPlayback();
    }
}

// Data models matching the Python API
[Serializable]
public class BeatMap
{
    public BeatMapMetadata metadata;
    public List<Target> targets;
}

[Serializable]
public class BeatMapMetadata
{
    public float duration;
    public float bpm;
    public string difficulty;
    public int target_count;
}

[Serializable]
public class Target
{
    public float time;
    public float[] position; // [x, y, z]
    public string type; // "hit", "hold", "dodge"
    public string hand; // "left", "right", "both"
    public float energy;
    public float? hold_duration;
}
