// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Common/AdditiveAlpha" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _TintColor ("TintColor", Color) = (0.5,0.5,0.5,0)
        _Brightness ("Brightness", Float) = 1
        _AlphaPower ("Alpha Power", Float) = 1
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float4 _TintColor;
        float _Brightness;
        float _AlphaPower;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend One One
            ZWrite Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 picture = TEX(_MainTex, i.uv);
                float4 c = picture * i.color * _TintColor;
                return float4(c.rgb * _Brightness * picture.a * pow(c.a, _AlphaPower), 1);
            }
            ENDCG
        }
    }
}
