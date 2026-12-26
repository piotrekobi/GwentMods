// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "Shaders/ToDelete/ImageLayerZBuffer" {
    Properties {
        _MainTex ("Texture", 2D) = "white" {}
        _Cutoff ("Alpha cutoff", Float) = 0.5
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #include "../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float _Cutoff;
        #include "../CardVertex.cginc"
        ENDCG
        Pass {
            // Depth only, so that the parts behind this one stay hidden
            ColorMask 0
            ZWrite On
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Depth
            float4 Depth(CardPixel i) : SV_Target { clip(TEX(_MainTex, i.uv).a - _Cutoff); return 0; }
            ENDCG
        }
        Pass {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Picture
            float4 Picture(CardPixel i) : SV_Target { return TEX(_MainTex, i.uv) * i.color; }
            ENDCG
        }
    }
}
