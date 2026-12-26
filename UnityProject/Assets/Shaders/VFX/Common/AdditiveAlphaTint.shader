// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Common/AdditiveAlphaTint" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _TintColor ("TintColor", Color) = (0.5,0.5,0.5,0)
        _Brightness ("Brightness", Float) = 1
        _Miplevel ("Mip level", Float) = 0
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float4 _TintColor;
        float _Brightness;
        float _Miplevel;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend One One
            Cull Off
            ZWrite Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 c = tex2Dlod(_MainTex, float4(TRANSFORM_TEX(i.uv, _MainTex), 0, _Miplevel)) * i.color * _TintColor;
                return float4(c.rgb * _Brightness * c.a, 1);
            }
            ENDCG
        }
    }
}
