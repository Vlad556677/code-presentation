using UnityEngine;

public class ObjectGrabber : MonoBehaviour
{
    [Header("References")]
    [SerializeField] private Camera playerCamera;

    [Header("Settings")]
    [SerializeField] private float holdDistance = 2.5f;
    [SerializeField] private KeyCode dropKey = KeyCode.Q;

    private MovableObject heldObject;
    private Rigidbody heldRigidbody;

    private bool previousIsKinematic;
    private bool previousUseGravity;

    private void Awake()
    {
        if (playerCamera == null)
        {
            playerCamera = GetComponentInChildren<Camera>();
        }

        if (playerCamera == null)
        {
            Debug.LogError("PlayerCamera �� �������!");
        }
    }

    private void Update()
    {
        if (heldObject != null && Input.GetKeyDown(dropKey))
        {
            DropObject();
        }
    }

    private void LateUpdate()
    {
        if (heldObject == null || playerCamera == null)
            return;

        Vector3 targetPosition =
            playerCamera.transform.position +
            playerCamera.transform.forward * holdDistance;

        heldObject.transform.position = targetPosition;
    }

    public void ToggleGrab(MovableObject target)
    {
        if (target == null)
            return;

        // ���� ��� ������ ���� ������ � ���������
        if (heldObject == target)
        {
            DropObject();
            return;
        }

        // �� ��������� ������� ��������� ��������� ������������
        if (heldObject != null)
            return;

        Rigidbody rb = target.GetComponent<Rigidbody>();

        if (rb == null)
        {
            Debug.LogError("� ������� ����������� Rigidbody!");
            return;
        }

        heldObject = target;
        heldRigidbody = rb;

        // ���������� �������������� ��������� ������
        previousIsKinematic = rb.isKinematic;
        previousUseGravity = rb.useGravity;

        // ��������� ������ �� ����� ���������
        rb.linearVelocity = Vector3.zero;
        rb.useGravity = false;
        rb.isKinematic = true;

        Debug.Log("������ ������: " + target.name);
    }

    public void DropObject()
    {
        if (heldObject == null)
            return;

        // ���������� �������������� ��������� ������
        heldRigidbody.isKinematic = previousIsKinematic;
        heldRigidbody.useGravity = previousUseGravity;

        Debug.Log("������ �������: " + heldObject.name);

        heldObject = null;
        heldRigidbody = null;
    }
}