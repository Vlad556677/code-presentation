using UnityEngine;

public class PlayerHealth : MonoBehaviour
{
    [Header("Health")]
    [SerializeField] private int maxHealth = 3;
    [SerializeField] private float invulnerabilityTime = 1.2f;

    private int currentHealth;
    private float nextDamageTime;
    private bool isDead;

    private void UpdateHealthUI()
    {
        if(GameManager.Instance != null)
        {
            GameManager.Instance.UpdateHealth(currentHealth, maxHealth);
        }
    }

    private void Start()
    {
        currentHealth = maxHealth;
        UpdateHealthUI();
    }
    public void TakeDamage(int damage)
    {
        if (isDead || Time.time < nextDamageTime)
            return;

        currentHealth = Mathf.Max(0, currentHealth - damage);
        nextDamageTime = Time.time + invulnerabilityTime;

        Debug.Log("Игрок получил урон. Здоровье: " + currentHealth);
        UpdateHealthUI();

        if (currentHealth <= 0)
        {
            isDead = true;
            if (GameManager.Instance != null)
                GameManager.Instance.LoseGame();
        }
    }
}