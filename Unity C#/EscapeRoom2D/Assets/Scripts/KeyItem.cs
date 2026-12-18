using UnityEngine;

public class KeyItem : MonoBehaviour
{
    public void Collect()
    {
        Debug.Log("Ключ подобран!");

        Destroy(gameObject);
    }
}