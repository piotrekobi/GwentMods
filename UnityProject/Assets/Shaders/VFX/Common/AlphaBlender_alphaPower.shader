// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Common/AlphaBlended_alphaPower" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _TintColor ("TintColor", Color) = (0.5,0.5,0.5,1)
        _AlphaMultiplier ("Alpha Multiplier", Float) = 1
        _AlphaExponent ("Alpha Exponent", Float) = 1
        _MIP ("MIP", Float) = 0
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float4 _TintColor;
        float _AlphaMultiplier;
        float _AlphaExponent;
        float _MIP;
        float _Cutoff;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 c = tex2Dlod(_MainTex, float4(TRANSFORM_TEX(i.uv, _MainTex), 0, _MIP)) * i.color * _TintColor;
                return float4(c.rgb * 2, saturate(pow(max(c.a, 0), _AlphaExponent) * _AlphaMultiplier));
            }
            ENDCG
        }
    }
}
