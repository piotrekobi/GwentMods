// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "Custom/Cards/CardCore/ImageLayerShader_ZbufferTint" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _CutOffThreshold ("Cut off", Range (0,1)) = 0.5
        _TintColor ("Tint Color", Color) = (0.5, 0.5, 0.5, 0.5)
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float _CutOffThreshold;
        float4 _TintColor;
        #include "../CardVertex.cginc"
        ENDCG
        Pass {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite on
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 c = TEX(_MainTex, i.uv) * i.color;
                clip(c.a - _CutOffThreshold);
                return float4(c.rgb * _TintColor.rgb * 2, c.a);
            }
            ENDCG
        }
    }
}
