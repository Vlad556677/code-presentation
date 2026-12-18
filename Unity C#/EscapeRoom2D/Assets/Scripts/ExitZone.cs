using UnityEngine;

public class ExitZone : MonoBehaviour
{
    private void OnTriggerEnter2D(Collider2D other)
    {
        PlayerMovement player =
            other.GetComponent<PlayerMovement>();

        if (player != null)
        {
            GameManager.Instance.WinGame();
        }
    }
}
