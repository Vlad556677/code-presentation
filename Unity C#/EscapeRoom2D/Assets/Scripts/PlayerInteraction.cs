using UnityEngine;

public class PlayerInteraction : MonoBehaviour
{
    private KeyItem nearbyKey;
    private ExitDoor nearbyDoor;

    private bool hasKey;

    private void Update()
    {
        if (!Input.GetKeyDown(KeyCode.E))
            return;

        if (nearbyKey != null)
        {
            nearbyKey.Collect();

            nearbyKey = null;
            hasKey = true;

            Debug.Log("У текбя появлися ключ!");
            return;
        }

        if (nearbyDoor != null)
        {
            if(!hasKey)
            {
                Debug.Log("Дверь заперта! Сначала найди ключ.");
                return;
            }

            nearbyDoor.Open();
        }
    }

    private void OnTriggerEnter2D(Collider2D other)
    {
        KeyItem key = other.GetComponent<KeyItem>();

        if (key != null)
        {
            nearbyKey = key;
            Debug.Log("Рядом ключ. Нажми Е, чтобы подобрать");
        }

        ExitDoor door = other.GetComponent<ExitDoor>();

        if(door != null)
        {
            nearbyDoor = door;
            Debug.Log("Рядом дверь. Нажжми Е для взаимодействия");
        }
    }

    private void OnTriggerExit2D(Collider2D other)
    {
        KeyItem key = other.GetComponent<KeyItem>();
        if (key != null && nearbyKey == key)
        {
            nearbyKey = null;
        }
        ExitDoor door = other.GetComponent<ExitDoor>();

        if (door != null && nearbyKey != door)
        {
            nearbyDoor = null;
        }
    }
}