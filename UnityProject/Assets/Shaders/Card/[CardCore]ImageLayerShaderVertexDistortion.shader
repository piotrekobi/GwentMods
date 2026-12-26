// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "Custom/Cards/CardCore/ImageLayerShaderVertexDistortion" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _OffsetStrength ("Offset Strength", Float) = 1
        _Frequency ("Frequency", Float) = 1
        _Speed ("Speed", Float) = 1
        _CutOffThreshold ("Cut off", Range (0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #define CARD_MOVE(v) MoveVertex(v)
        #include "../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float _OffsetStrength;
        float _Frequency;
        float _Speed;
        float _CutOffThreshold;
        void MoveVertex(inout CardInput v) { v.vertex.x += Wave(v.uv.y, _Frequency, _Time.y * _Speed) * _OffsetStrength * v.color.r; }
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
                clip(c.a - _CutOffThreshold);
                return c;
            }
            ENDCG
        }
    }
}
