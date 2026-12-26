// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/PremiumCards/MaskedGlow" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _Glow ("Glow", 2D) = "white" {}
        _GlowValue ("GlowValue", Float) = 0
        _GlowColor ("GlowColor", Color) = (0.7720588,0.7501343,0.5733672,1)
        [HideInInspector] _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
        [MaterialToggle] PixelSnap ("Pixel snap", Float) = 0
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        sampler2D _Glow; float4 _Glow_ST;
        float _GlowValue;
        float4 _GlowColor;
        float _Cutoff;
        float PixelSnap;
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 c = TEX(_MainTex, i.uv) * i.color;
                c.rgb += TEX(_Glow, i.uv).rgb * _GlowColor.rgb * _GlowValue;
                return c;
            }
            ENDCG
        }
    }
}
