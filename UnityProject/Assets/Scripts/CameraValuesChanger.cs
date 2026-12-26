using UnityEngine;

namespace GwentUnity
{
    public class CameraValuesChanger : AAppearanceComponent
    {
        public float fov;
        public float camDistance;
        public float nearClippingPlane = 5.0f;
        public float farClippingPlane = 270f;
    }
}
