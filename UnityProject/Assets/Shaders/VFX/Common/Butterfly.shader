// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Common/Butterfly" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _TintColor ("Color tint", Color) = (1,1,1,1)
        _Timemultiplier ("Time multiplier", Float) = 0
        _Offsetamount ("Offset amount", Float) = 1
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #define CARD_MOVE(v) MoveVertex(v)
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float4 _TintColor;
        float _Timemultiplier;
        float _Offsetamount;
        float _Cutoff;
        void MoveVertex(inout CardInput v) { v.vertex.y += abs(v.uv.x - 0.5) * sin(_Time.y * _Timemultiplier) * _Offsetamount; }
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
                return TEX(_MainTex, i.uv) * i.color * _TintColor;
            }
            ENDCG
        }
    }
}
