
using UnityEngine;

[RequireComponent(typeof(Rigidbody2D))]
public class EnemyAI : MonoBehaviour
{
    [Header("Player")]
    [SerializeField] private Transform player;

    [Header("Movement")]
    [SerializeField] private float patrolSpeed = 1.5f;
    [SerializeField] private float chaseSpeed = 3f;

    [Header("Detection")]
    [SerializeField] private float detectionRadius = 4f;

    [Header("Patrol")]
    [SerializeField] private float patrolDistance = 2f;

    private Rigidbody2D rb;

    private float startX;
    private float patrolDirection = 1f;

    private bool isChasing;

    private void Awake()
    {
        rb = GetComponent<Rigidbody2D>();

        startX = rb.position.x;
    }

    private void Update()
    {
        if (player == null)
            return;

        Vector2 directionToPlayer =
            (Vector2)player.position - rb.position;

        bool shouldChase =
            directionToPlayer.sqrMagnitude <=
            detectionRadius * detectionRadius;

        if (shouldChase != isChasing)
        {
            isChasing = shouldChase;

            if (isChasing)
            {
                Debug.Log("Противник заметил игрока!");
            }
            else
            {
                Debug.Log("Противник потерял игрока.");
            }
        }
    }

    private void FixedUpdate()
    {
        if (player != null && isChasing)
        {
            Vector2 direction =
                ((Vector2)player.position - rb.position).normalized;

            rb.linearVelocity = direction * chaseSpeed;

            return;
        }

        // Патрулирование между двумя точками

        if (rb.position.x >= startX + patrolDistance)
        {
            patrolDirection = -1f;
        }
        else if (rb.position.x <= startX - patrolDistance)
        {
            patrolDirection = 1f;
        }

        rb.linearVelocity =
            new Vector2(patrolDirection * patrolSpeed, 0f);
    }
}
