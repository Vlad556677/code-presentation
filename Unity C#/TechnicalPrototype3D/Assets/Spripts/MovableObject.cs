using UnityEngine;

[RequireComponent(typeof(Rigidbody))]
public class MovableObject : MonoBehaviour, IInteractable
{
    [SerializeField] private ObjectGrabber objectGrabber;

    public void Interact()
    {
        if (objectGrabber == null)
        {
            Debug.LogError(
                "ObjectGrabber не назначен для " + gameObject.name
            );
            return;
        }

        objectGrabber.ToggleGrab(this);
    }
}