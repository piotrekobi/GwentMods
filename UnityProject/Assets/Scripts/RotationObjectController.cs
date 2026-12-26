using UnityEngine;

namespace GwentUnity
{
    public class BaseObjectController : MonoBehaviour {}

    public class RotationObjectController : BaseObjectController
    {
        public float XRotationStart;
        public float YRotationStart;
        public float XRotationEnd;
        public float YRotationEnd;
    }

    public class PositionObjectController : BaseObjectController
    {
        public Vector3 FromPositionOffsetValue;
        public Vector3 ToPositionOffsetValue;
        public Vector3 MaximalAbsoluteDisplacement;
    }
}
