// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/VertexAnimation/ParticleVertAnimation" {
    Properties {
        _MainTex ("Texture", 2D) = "white" {}
        _VertexAnimation ("Animation", 2D) = "white" {}
        _AnimationLength ("Original Animation Length", float) = 1
        _MaxOffset ("Max Offset", float) = 1
        _ScaleMulti ("Scale Multi", float) = 1
        _TimeScale ("Time Scale", float) = 1
        _CutOff ("Cut Off", Range(0,1)) = .5
    }
    SubShader {
        Tags { "Queue"="Geometry" "RenderType"="Opaque" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #define CARD_UV2
        #define CARD_MOVE(v) MoveVertex(v)
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        sampler2D _VertexAnimation; float4 _VertexAnimation_ST;
        float _AnimationLength;
        float _MaxOffset;
        float _ScaleMulti;
        float _TimeScale;
        float _CutOff;
        void MoveVertex(inout CardInput v) { v.vertex.xyz = v.vertex.xyz * _ScaleMulti + VertexFrame(_VertexAnimation, v.uv2.x, _Time.y * _TimeScale / max(_AnimationLength, 0.001)) * _MaxOffset; }
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Cull Off
            ZWrite On
            ZTest LEqual
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float4 c = TEX(_MainTex, i.uv) * i.color;
                clip(c.a - _CutOff);
                return float4(c.rgb, 1);
            }
            ENDCG
        }
    }
}
