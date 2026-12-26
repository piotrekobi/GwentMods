// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Effects/ImageLayerShaderFlag" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _WaveSpeed ("Wave Speed", float) = 50.0
        _WaveStrength ("Wave Strength", float) = 1.0
        _ShadowStrength ("Shadow Strength", float) = .25
        _TintColor ("Tint Color", color) = (.5,.5,.5,.5)
        _Offset ("Offset", float) = 0
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #define CARD_MOVE(v) MoveVertex(v)
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float _WaveSpeed;
        float _WaveStrength;
        float _ShadowStrength;
        float4 _TintColor;
        float _Offset;
        float _Cutoff;
        void MoveVertex(inout CardInput v) { v.vertex.z += sin(v.uv.x * 6.2832 + _Time.x * _WaveSpeed + _Offset) * _WaveStrength * v.uv.x; }
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 c = TEX(_MainTex, i.uv) * i.color;
                float shade = 1 - _ShadowStrength * (0.5 - 0.5 * cos(i.uv.x * 6.2832 + _Time.x * _WaveSpeed + _Offset)) * i.uv.x;
                return float4(c.rgb * _TintColor.rgb * 2 * shade, c.a);
            }
            ENDCG
        }
    }
}
