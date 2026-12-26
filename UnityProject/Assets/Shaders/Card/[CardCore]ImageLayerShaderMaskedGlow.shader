// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "Custom/Cards/CardCore/ImageLayerShaderMaskedGlow" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _Noise ("Noise", 2D) = "white" {}
        _Mask ("Mask", 2D) = "white" {}
        _TintColor ("Tint color", Color) = (1,1,1,1)
        _Intensity ("Intensity", Range(0,15)) = 1.0
        _Speed ("Speed", Range(-2,2)) = 1.0
        _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        sampler2D _Noise; float4 _Noise_ST;
        sampler2D _Mask; float4 _Mask_ST;
        float4 _TintColor;
        float _Intensity;
        float _Speed;
        float _Cutoff;
        #include "../CardVertex.cginc"
        ENDCG
        Pass {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite On
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 c = TEX(_MainTex, i.uv);
                clip(c.a - _Cutoff);
                float glow = TEX(_Noise, i.uv + float2(0, _Time.y * _Speed)).r * TEX(_Mask, i.uv).r;
                c.rgb += glow * _TintColor.rgb * _Intensity;
                return c;
            }
            ENDCG
        }
    }
}
