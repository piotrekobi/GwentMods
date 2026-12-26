// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "Custom/Particle/AlphaBlendedCC" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _maxParticleAlpha ("maxParticleAlpha", Range(0, 1)) = 1
        _TintColor ("TintColor", Color) = (0.5,0.5,0.5,1)
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float _maxParticleAlpha;
        float4 _TintColor;
        float _Cutoff;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend SrcAlpha OneMinusSrcAlpha
            Cull Off
            ZWrite Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 c = TEX(_MainTex, i.uv) * i.color * _TintColor;
                return float4(c.rgb * 2, min(c.a, _maxParticleAlpha));
            }
            ENDCG
        }
    }
}
