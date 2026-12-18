using UnityEngine;

public class DoorController : MonoBehaviour
{
    [Header("References")]
    [SerializeField] private PressurePlate pressurePlate;

    [Header("Door Settings")]
    [SerializeField] private float openHeight = 3.5f;
    [SerializeField] private float openSpeed = 2.5f;

    private Vector3 closedPosition;
    private Vector3 openedPosition;

    private bool isOpening;
    private bool hasOpened;

    private void Awake()
    {
        closedPosition = transform.position;

        openedPosition = closedPosition +
            Vector3.up * openHeight;

        if (pressurePlate == null)
        {
            Debug.LogError(
                "PressurePlate не назначена для двери!"
            );
        }
    }

    private void OnEnable()
    {
        if (pressurePlate == null)
            return;

        // Подписываемся на событие платформы
        pressurePlate.OnPlatformActivated += OpenDoor;

        // Проверяем, не была ли платформа активирована раньше
        if (pressurePlate.IsActivated)
        {
            OpenDoor();
        }
    }

    private void OnDisable()
    {
        if (pressurePlate != null)
        {
            // Отписываемся от события
            pressurePlate.OnPlatformActivated -= OpenDoor;
        }
    }

    private void OpenDoor()
    {
        if (hasOpened)
            return;

        isOpening = true;

        Debug.Log("Дверь начинает открываться!");
    }

    private void Update()
    {
        if (!isOpening)
            return;

        // Плавно перемещаем дверь вверх
        transform.position = Vector3.MoveTowards(
            transform.position,
            openedPosition,
            openSpeed * Time.deltaTime
        );

        // Проверяем, достигла ли дверь конечной позиции
        if (Vector3.Distance(
            transform.position,
            openedPosition
        ) < 0.01f)
        {
            transform.position = openedPosition;

            isOpening = false;
            hasOpened = true;

            Debug.Log("Дверь полностью открыта!");
        }
    }
}