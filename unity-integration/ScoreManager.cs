using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// Simple score tracking for the rhythm game.
/// Attach to a UI Canvas GameObject.
/// </summary>
public class ScoreManager : MonoBehaviour
{
    [Header("UI Elements")]
    public Text scoreText;
    public Text comboText;
    public Text accuracyText;

    private int currentScore = 0;
    private int currentCombo = 0;
    private int maxCombo = 0;
    private int totalHits = 0;
    private int perfectHits = 0;
    private int goodHits = 0;
    private int missedHits = 0;

    void Start()
    {
        UpdateUI();
    }

    public void AddScore(int points)
    {
        currentScore += points * (1 + currentCombo / 10); // Combo multiplier
        currentCombo++;
        totalHits++;

        if (points == 100) perfectHits++;
        else if (points == 75) goodHits++;

        if (currentCombo > maxCombo)
        {
            maxCombo = currentCombo;
        }

        UpdateUI();
    }

    public void OnMiss()
    {
        currentCombo = 0;
        missedHits++;
        totalHits++;
        UpdateUI();
    }

    private void UpdateUI()
    {
        if (scoreText != null)
        {
            scoreText.text = $"Score: {currentScore:N0}";
        }

        if (comboText != null)
        {
            comboText.text = currentCombo > 0 ? $"Combo: x{currentCombo}" : "";
        }

        if (accuracyText != null && totalHits > 0)
        {
            float accuracy = (float)(perfectHits + goodHits) / totalHits * 100f;
            accuracyText.text = $"Accuracy: {accuracy:F1}%";
        }
    }

    public void Reset()
    {
        currentScore = 0;
        currentCombo = 0;
        maxCombo = 0;
        totalHits = 0;
        perfectHits = 0;
        goodHits = 0;
        missedHits = 0;
        UpdateUI();
    }

    public string GetFinalStats()
    {
        return $"Final Score: {currentScore:N0}\n" +
               $"Max Combo: {maxCombo}\n" +
               $"Perfect: {perfectHits}\n" +
               $"Good: {goodHits}\n" +
               $"Missed: {missedHits}";
    }
}
