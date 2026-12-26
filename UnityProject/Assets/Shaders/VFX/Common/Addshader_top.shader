// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Special/AddTop" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _TintColor ("TintColor", Color) = (1,1,1,1)
        _Multiplayer ("Multiplayer", Float) = 1
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float4 _TintColor;
        float _Multiplayer;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend One One
            ZTest Always
            ZWrite Off
            ColorMask RGB
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 c = TEX(_MainTex, i.uv) * i.color * _TintColor;
                return float4(c.rgb * c.a * _Multiplayer, 1);
            }
            ENDCG
        }
    }
}
