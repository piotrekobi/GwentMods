// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "Custom/WallLight" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _MaskTexture ("Mask Texture", 2D) = "white" {}
        _TimeMultiplier ("Time Multiplier", Float) = 0.1
        _TimeV ("TimeV", Float) = 0
        _Colorsubstract ("Color substract", Float) = 0.5
        _ColorMultiplier ("Color Multiplier", Float) = 1
        _MaskExponent ("Mask Exponent", Float) = 1
        _MaskScale ("Mask Scale", Float) = 1
        _TimeOffset ("Time Offset", Float) = 0
        _TintColor ("Tint Color", Color) = (1,1,1,1)
        _Miplevel ("Mip level", Float) = 0
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        sampler2D _MaskTexture; float4 _MaskTexture_ST;
        float _TimeMultiplier;
        float _TimeV;
        float _Colorsubstract;
        float _ColorMultiplier;
        float _MaskExponent;
        float _MaskScale;
        float _TimeOffset;
        float4 _TintColor;
        float _Miplevel;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend One One
            ZWrite Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float t = _Time.y * _TimeMultiplier + _TimeOffset;
                float2 uv = TRANSFORM_TEX(i.uv, _MainTex) + float2(t, t * _TimeV);
                float3 light = max(tex2Dlod(_MainTex, float4(uv, 0, _Miplevel)).rgb - _Colorsubstract, 0) * _ColorMultiplier;
                float mask = pow(max(TEX(_MaskTexture, i.uv).r, 0), _MaskExponent) * _MaskScale;
                return float4(light * mask * _TintColor.rgb * i.color.rgb * i.color.a, 1);
            }
            ENDCG
        }
    }
}
