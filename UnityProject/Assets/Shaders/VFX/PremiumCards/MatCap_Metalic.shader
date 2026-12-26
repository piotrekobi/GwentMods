// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Special/MatCap_Metalic" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _TintColor ("TintColor", Color) = (1,1,1,1)
        _MatCap ("MatCap", 2D) = "white" {}
        _SpecBrightness ("SpecBrightness", Float) = 0
        _SpecContrast ("SpecContrast", Float) = 1
        _Color ("Color", Color) = (1,1,1,1)
        _LightRotation ("LightRotation", Float) = 0
        _NormalPower ("NormalPower", Float) = 1
        _Normal_Detail ("Normal_Detail", Float) = 0
        _LightMask ("LightMask", 2D) = "white" {}
        _CutOut ("CutOut", Float) = 1
        _SaturationLevel ("SaturationLevel", Float) = 1
        [MaterialToggle] _MetalicLighting ("Metalic/Lighting", Float) = 0
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="AlphaTest" "RenderType"="TransparentCutout" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #define CARD_NORMAL
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float4 _TintColor;
        sampler2D _MatCap; float4 _MatCap_ST;
        float _SpecBrightness;
        float _SpecContrast;
        float4 _Color;
        float _LightRotation;
        float _NormalPower;
        float _Normal_Detail;
        sampler2D _LightMask; float4 _LightMask_ST;
        float _CutOut;
        float _SaturationLevel;
        float _MetalicLighting;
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
                float3 rgb = Saturation(c.rgb * _TintColor.rgb, _SaturationLevel);
                return float4(_MetalicLighting > 0.5 ? rgb * (1 + shine) : rgb + shine, 1);
            }
            ENDCG
        }
    }
}
