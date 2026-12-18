using UnityEngine;

public class RaycastInteractor : MonoBehaviour
{
    [Header("Settings")]
    [SerializeField] private Camera playerCamera;
    [SerializeField] private float interactionDistance = 4f;
    [SerializeField] private KeyCode interactionKey = KeyCode.E;

    private void Awake()
    {
        if (playerCamera == null)
        {
            playerCamera = GetComponentInChildren<Camera>();
        }

        if (playerCamera == null)
        {
            Debug.LogError("Камера игрока не найдена!");
        }
    }

    private void Update()
    {
        if (playerCamera == null)
            return;

        CheckInteraction();
    }

    private void CheckInteraction()
    {
        Ray ray = new Ray(
            playerCamera.transform.position,
            playerCamera.transform.forward
        );

        if (Physics.Raycast(
            ray,
            out RaycastHit hit,
            interactionDistance,
            Physics.DefaultRaycastLayers,
            QueryTriggerInteraction.Ignore))
        {
            Debug.DrawRay(
                ray.origin,
                ray.direction * hit.distance,
                Color.green
            );

            if (Input.GetKeyDown(interactionKey))
            {
                IInteractable interactable =
                    hit.collider.GetComponent<IInteractable>();

                if (interactable != null)
                {
                    interactable.Interact();
                }
            }
        }
        else
        {
            Debug.DrawRay(
                ray.origin,
                ray.direction * interactionDistance,
                Color.red
            );
        }
    }
}