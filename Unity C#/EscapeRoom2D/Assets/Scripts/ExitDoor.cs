using UnityEngine;

[RequireComponent(typeof(SpriteRenderer))]
public class ExitDoor : MonoBehaviour
{
    private Collider2D blockingCollider;
    private SpriteRenderer spriteRenderer;

    private bool isOpen;

    private void Awake()
    {
        spriteRenderer = GetComponent<SpriteRenderer>();

        Collider2D[] colliders = GetComponents<Collider2D>();

        foreach (Collider2D col in colliders)
        {
            if (!col.isTrigger)
            {
                blockingCollider = col;
                break;
            }
        }

        if (blockingCollider == null)
        {
            Debug.LogError("У двери отсутствует физический Collider!");
        }
    }
    public void Open()
    {
        if (isOpen)
            return;

        isOpen = true;

        if (blockingCollider != null)
            blockingCollider.enabled = false;

        spriteRenderer.color = Color.green;

        Debug.Log("Дверь открыта! Можно входить!");
    }
}

