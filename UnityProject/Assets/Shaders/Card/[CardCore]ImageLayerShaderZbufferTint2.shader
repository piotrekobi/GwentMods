// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "Custom/Cards/CardCore/ImageLayerShader_ZbufferTint2" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _TintColor ("TintColor", Color) = (1,1,1,1)
        _ColorMult ("ColorMult", Float) = 1
        _Cutoff ("Cutoff", Range(0, 1)) = 0.1
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="TransparentCutout" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float4 _TintColor;
        float _ColorMult;
        float _Cutoff;
        #include "../CardVertex.cginc"
        ENDCG
        Pass {
            Blend SrcAlpha OneMinusSrcAlpha
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 c = TEX(_MainTex, i.uv) * i.color * _TintColor;
                clip(c.a - _Cutoff);
                return float4(c.rgb * _ColorMult, c.a);
            }
            ENDCG
        }
    }
}
