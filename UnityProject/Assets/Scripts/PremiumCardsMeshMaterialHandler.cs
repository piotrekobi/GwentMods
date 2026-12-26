using System;
using UnityEngine;
using GwentUnity;

namespace GwentVisuals
{
    public class ACardAppearanceRegistree : MonoBehaviour
    {
        [SerializeField]
        protected CardAppearance CardAppearance;

        public virtual void OnSerializeSetup(CardAppearance cardAppearance) { }
    }

    [System.Serializable]
    public class AMaterialAssigments
    {
        public Renderer[] Renderers;
        public int[] MaterialIndex;
        public Material Material;
        public string[] Assigments;
    }

    [System.Serializable]
    public class CardAppearanceMaterialAssigments : AMaterialAssigments
    {
        [SerializeField]
        private CardAppearance m_CardAppearance;
    }

    public class PremiumCardsMeshMaterialHandler : ACardAppearanceRegistree
    {
        public CardAppearanceMaterialAssigments[] PremiumTextureAssigments;
    }
}
