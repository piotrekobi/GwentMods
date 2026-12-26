// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "Shader Forge/Additive_Mask_2UV_Sets" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _TintColor ("Color", Color) = (0.5,0.5,0.5,1)
        _TextureMask ("Texture Mask", 2D) = "white" {}
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #define CARD_UV2
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float4 _TintColor;
        sampler2D _TextureMask; float4 _TextureMask_ST;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend SrcAlpha One
            ColorMask RGB
            ZWrite Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 c = TEX(_MainTex, i.uv) * i.color * _TintColor;
                return float4(c.rgb * 2, c.a * TEX(_TextureMask, i.uv2).r);
            }
            ENDCG
        }
    }
}
