// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Effects/TextureOffsetMesh" {
    Properties {
        _Tint ("Tint", Color) = (1,1,1,1)
        _AlphaMask ("AlphaMask", 2D) = "white" {}
        _MainTex ("MainTex", 2D) = "white" {}
        _TimeMULT ("TimeMULT", Float) = 0.5
        _TimeMULT2 ("TimeMULT2", Float) = 1
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        float4 _Tint;
        sampler2D _AlphaMask; float4 _AlphaMask_ST;
        sampler2D _MainTex; float4 _MainTex_ST;
        float _TimeMULT;
        float _TimeMULT2;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend One One
            ZWrite Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float3 a = TEX(_MainTex, i.uv + float2(0, _Time.y * _TimeMULT)).rgb;
                float3 b = TEX(_MainTex, i.uv + float2(0, _Time.y * _TimeMULT2)).rgb;
                return float4(a * b * _Tint.rgb * i.color.rgb * TEX(_AlphaMask, i.uv).r * i.color.a, 1);
            }
            ENDCG
        }
    }
}
