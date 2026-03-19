using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;

/// <summary>
/// Component for individual VR rhythm game targets.
/// Handles hit detection, timing windows, and visual feedback.
/// Attach to your target prefabs.
/// </summary>
[RequireComponent(typeof(Collider))]
public class VRTarget : MonoBehaviour
{
    [Header("Target Properties")]
    public float hitTime;
    public string targetType = "hit";
    public string requiredHand = "both";
    public float energy = 1.0f;
    public float holdDuration = 0f;

    [Header("Timing Windows (seconds)")]
    public float perfectWindow = 0.05f;
    public float goodWindow = 0.1f;
    public float okWindow = 0.2f;

    [Header("Visual Feedback")]
    public Material perfectMaterial;
    public Material goodMaterial;
    public Material missMaterial;
    public GameObject hitParticles;

    private bool hasBeenHit = false;
    private float spawnTime;
    private Renderer targetRenderer;
    private AudioSource audioSource;

    void Start()
    {
        spawnTime = Time.time;
        targetRenderer = GetComponent<Renderer>();
        audioSource = GetComponent<AudioSource>();

        // Scale visual intensity based on energy
        if (targetRenderer != null)
        {
            Color baseColor = targetRenderer.material.color;
            baseColor.a = 0.5f + (energy * 0.5f);
            targetRenderer.material.color = baseColor;
        }
    }

    void Update()
    {
        // Auto-destroy if missed
        float timeSinceSpawn = Time.time - spawnTime;
        float timeUntilHit = hitTime - GetCurrentSongTime();

        if (timeUntilHit < -okWindow && !hasBeenHit)
        {
            OnMiss();
        }

        // Pulse visual as hit time approaches
        if (!hasBeenHit && targetRenderer != null)
        {
            float pulse = Mathf.PingPong(Time.time * 2f, 1f);
            transform.localScale = Vector3.one * (1f + pulse * 0.1f);
        }
    }

    private float GetCurrentSongTime()
    {
        // Get time from the AudioSource playing the song
        var loader = FindObjectOfType<BeatMapLoader>();
        if (loader != null && loader.audioSource != null)
        {
            return loader.audioSource.time;
        }
        return 0f;
    }

    /// <summary>
    /// Called by XR Interaction Toolkit when a controller enters the trigger
    /// </summary>
    void OnTriggerEnter(Collider other)
    {
        if (hasBeenHit) return;

        // Check if it's a VR controller
        var controller = other.GetComponent<XRBaseController>();
        if (controller == null) return;

        // Check hand requirement
        bool isLeftHand = other.CompareTag("LeftHand");
        bool isRightHand = other.CompareTag("RightHand");

        if (requiredHand == "left" && !isLeftHand) return;
        if (requiredHand == "right" && !isRightHand) return;

        // Calculate timing accuracy
        float currentTime = GetCurrentSongTime();
        float timingError = Mathf.Abs(currentTime - hitTime);

        // Determine hit quality
        HitQuality quality = GetHitQuality(timingError);
        OnHit(quality);

        // Haptic feedback
        controller.SendHapticImpulse(energy, 0.1f);
    }

    private HitQuality GetHitQuality(float timingError)
    {
        if (timingError <= perfectWindow) return HitQuality.Perfect;
        if (timingError <= goodWindow) return HitQuality.Good;
        if (timingError <= okWindow) return HitQuality.Ok;
        return HitQuality.Miss;
    }

    private void OnHit(HitQuality quality)
    {
        hasBeenHit = true;

        // Visual feedback
        if (targetRenderer != null && quality != HitQuality.Miss)
        {
            switch (quality)
            {
                case HitQuality.Perfect:
                    targetRenderer.material = perfectMaterial;
                    break;
                case HitQuality.Good:
                    targetRenderer.material = goodMaterial;
                    break;
            }
        }

        // Particle effects
        if (hitParticles != null)
        {
            Instantiate(hitParticles, transform.position, Quaternion.identity);
        }

        // Audio feedback
        if (audioSource != null)
        {
            audioSource.Play();
        }

        // Score tracking
        var scoreManager = FindObjectOfType<ScoreManager>();
        if (scoreManager != null)
        {
            int points = quality switch
            {
                HitQuality.Perfect => 100,
                HitQuality.Good => 75,
                HitQuality.Ok => 50,
                _ => 0
            };
            scoreManager.AddScore(points);
        }

        // Destroy after short delay
        Destroy(gameObject, 0.2f);
    }

    private void OnMiss()
    {
        hasBeenHit = true;

        // Visual feedback
        if (targetRenderer != null && missMaterial != null)
        {
            targetRenderer.material = missMaterial;
        }

        // Score penalty
        var scoreManager = FindObjectOfType<ScoreManager>();
        if (scoreManager != null)
        {
            scoreManager.OnMiss();
        }

        Destroy(gameObject, 0.5f);
    }
}

public enum HitQuality
{
    Perfect,
    Good,
    Ok,
    Miss
}
