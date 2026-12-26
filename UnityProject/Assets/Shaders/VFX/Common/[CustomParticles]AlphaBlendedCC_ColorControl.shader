// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "Custom/Particle/AlphaBlendedCC_ColorControl" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _maxParticleBrightness ("maxParticleBrightness", Range(0, 5)) = 1
        _TintColor ("TintColor", Color) = (0.5,0.5,0.5,1)
        _HSV_Saturation ("HSV_Saturation", Range(0, 2)) = 1
        _HSV_Value ("HSV_Value", Range(0, 5)) = 1
        _RED ("RED", Range(0, 1)) = 1
        _GREEN ("GREEN", Range(0, 1)) = 1
        _BLUE ("BLUE", Range(0, 1)) = 1
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float _maxParticleBrightness;
        float4 _TintColor;
        float _HSV_Saturation;
        float _HSV_Value;
        float _RED;
        float _GREEN;
        float _BLUE;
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
                float3 rgb = Saturation(c.rgb * float3(_RED, _GREEN, _BLUE) * 2, _HSV_Saturation) * _HSV_Value;
                return float4(min(rgb, _maxParticleBrightness), c.a);
            }
            ENDCG
        }
    }
}
