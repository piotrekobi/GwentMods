// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Special/MatCap_Metalic_Shadow" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _MatCap ("MatCap", 2D) = "white" {}
        _SpecBrightness ("SpecBrightness", Float) = 0
        _SpecContrast ("SpecContrast", Float) = 1
        _Color ("Color", Color) = (1,1,1,1)
        _LightRotation ("LightRotation", Float) = 0
        _NormalPower ("NormalPower", Float) = 1
        _Normal_Detail ("Normal_Detail", Float) = 0
        _LightMask ("LightMask", 2D) = "white" {}
        _CutOut ("CutOut", Float) = 1
        _Light ("Light", Color) = (0.5,0.5,0.5,1)
        _Shadow ("Shadow", Range(0, 1)) = 0
        _ShadowMask ("ShadowMask", 2D) = "white" {}
        _Speed ("Speed", Float) = 1
        _LightDirection ("LightDirection", Vector) = (1,1,1,0)
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="AlphaTest" "RenderType"="TransparentCutout" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #define CARD_NORMAL
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        sampler2D _MatCap; float4 _MatCap_ST;
        float _SpecBrightness;
        float _SpecContrast;
        float4 _Color;
        float _LightRotation;
        float _NormalPower;
        float _Normal_Detail;
        sampler2D _LightMask; float4 _LightMask_ST;
        float _CutOut;
        float4 _Light;
        float _Shadow;
        sampler2D _ShadowMask; float4 _ShadowMask_ST;
        float _Speed;
        float4 _LightDirection;
        float _Cutoff;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float3 n = normalize(i.normal);
                float2 cap = Rotate(n.xy * _NormalPower + (TEX(_MainTex, i.uv).rg - 0.5) * _Normal_Detail, _LightRotation) * 0.5 + 0.5;
                float3 shine = pow(max(tex2D(_MatCap, cap).rgb, 1e-4), _SpecContrast) * _SpecBrightness * TEX(_LightMask, i.uv).r;
                float4 c = TEX(_MainTex, i.uv) * _Color;
                clip(c.a * _CutOut - 0.5);
                float lit = saturate(dot(n, normalize(_LightDirection.xyz + 1e-5)) * 0.5 + 0.5);
                float shade = 1 - _Shadow * (1 - lit) * TEX(_ShadowMask, i.uv + float2(_Time.y * _Speed * 0.05, 0)).r;
                return float4((c.rgb * (0.5 + _Light.rgb) + shine) * shade, 1);
            }
            ENDCG
        }
    }
}
