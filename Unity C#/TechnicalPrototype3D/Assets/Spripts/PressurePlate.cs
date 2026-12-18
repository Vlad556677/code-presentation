using UnityEngine;
using System;

public class PressurePlate : MonoBehaviour
{
    // Событие активации платформы
    public event Action OnPlatformActivated;

    public bool IsActivated { get; private set; }

    private void OnTriggerEnter(Collider other)
    {
        if (IsActivated)
            return;

        // Проверяем, является ли объект переносимым
        MovableObject movableObject =
            other.GetComponentInParent<MovableObject>();

        if (movableObject == null)
            return;

        // Активируем платформу
        IsActivated = true;

        Debug.Log("Платформа активирована!");

        // Отправляем событие другим объектам
        OnPlatformActivated?.Invoke();
    }
}