using UnityEngine;

public class InteractableObject : MonoBehaviour, IInteractable
{
    [Header("Settings")]
    [SerializeField] private Renderer objectRenderer;
    [SerializeField] private Color activatedColor = Color.green;

    private Color defaultColor;
    private bool isActivated;

    private void Awake()
    {
        if (objectRenderer == null)
        {
            objectRenderer = GetComponent<Renderer>();
        }

        if (objectRenderer != null)
        {
            defaultColor = objectRenderer.material.color;
        }
        else
        {
            Debug.LogError("Renderer не найден на " + gameObject.name);
        }
    }

    public void Interact()
    {
        if (objectRenderer == null)
            return;

        isActivated = !isActivated;

        objectRenderer.material.color = isActivated
            ? activatedColor
            : defaultColor;

        Debug.Log(gameObject.name +
            (isActivated ? " активирован!" : " деактивирован!"));
    }
}