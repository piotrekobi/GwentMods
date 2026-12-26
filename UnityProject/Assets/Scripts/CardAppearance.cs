using UnityEngine;
using System.Collections.Generic;

#pragma warning disable 0414

namespace GwentUnity
{
    public abstract class AAppearanceComponent : MonoBehaviour
    {
    }

    public class CardAppearance : MonoBehaviour
    {
        [SerializeField]
        private AAppearanceComponent[] m_ActiveComponents = null;

        [SerializeField] private List<Animator> m_AllAnimators = new List<Animator>();
        [SerializeField] private List<ParticleSystem> m_AllParticles = new List<ParticleSystem>();
        [SerializeField] private List<Renderer> m_AllRenderers = new List<Renderer>();
    }
}
