
using TMPro;
using Unity.Scripting.LifecycleManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

public partial class GameManager : MonoBehaviour
{
    [AutoStaticsCleanup]
    public static GameManager Instance { get; private set; }

    [Header("UI")]
    [SerializeField] private TMP_Text healthText;
    [SerializeField] private GameObject endPanel;
    [SerializeField] private TMP_Text endMessageText;

    private bool isGameEnded;

    private void Awake()
    {
        if (Instance != null && Instance != this)
        {
            Destroy(gameObject);
            return;
        }

        Instance = this;

        Time.timeScale = 1f;

        if (endPanel != null)
        {
            endPanel.SetActive(false);
        }
    }

    private void Update()
    {
        if (isGameEnded && Input.GetKeyDown(KeyCode.R))
        {
            RestartGame();
        }
    }

    public void UpdateHealth(int currentHealth, int maxHealth)
    {
        if (healthText != null)
        {
            healthText.text =
                "Здоровье: " + currentHealth + " / " + maxHealth;
        }
    }

    public void WinGame()
    {
        EndGame("You win\nТы выбрался из комнаты.\nНажми R, чтобы начать заново.");
    }

    public void LoseGame()
    {
        EndGame("Game over\nЗдоровье закончилось.\nНажми R, чтобы попробовать снова.");
    }

    private void EndGame(string message)
    {
        if (isGameEnded)
            return;

        isGameEnded = true;

        if (endMessageText != null)
        {
            endMessageText.text = message;
        }

        if (endPanel != null)
        {
            endPanel.SetActive(true);
        }

        Debug.Log(message);

        Time.timeScale = 0f;
    }

    public void RestartGame()
    {
        Time.timeScale = 1f;

        SceneManager.LoadScene(
            SceneManager.GetActiveScene().name
        );
    }
}
