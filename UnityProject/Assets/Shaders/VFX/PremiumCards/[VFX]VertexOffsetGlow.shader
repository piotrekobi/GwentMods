// Preview of an effect in the Unity editor. In the game, the game's own shader with this name is used.
Shader "VFX/Effects/VertexOffsetGlow" {
    Properties {
        _MainTex ("MainTex", 2D) = "white" {}
        _MoveDir ("Movement Direction", Vector) = (1,1,1,0)
        _MovementStrength ("Movement Strength", Float) = .5
        _WaveFrequency ("Wave Frequency", Float) = 5
        _VertexSpeed ("Vertex Speed", Float) = 0.25
        _GlowOffset ("Glow Offset", Float) = 1
        _RimCol ("Rim Color", Color) = (0, 0, 0, 1)
        _Falloff ("Falloff", Float) = 5
        _Transparency ("Transparency", Float) = 15
        _FlowMap ("Flow Map", 2D) = "bump" {}
        _OffsetAmount ("Offset amount", Float) = -0.65
        _Speed ("Speed", Float) = 0.25
        _Cutoff ("Alpha cutoff", Range(0,1)) = 0.5
    }
    SubShader {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        CGINCLUDE
        #pragma target 3.0
        #define CARD_NORMAL
        #define CARD_MOVE(v) MoveVertex(v)
        #include "../../CardPreview.cginc"
        sampler2D _MainTex; float4 _MainTex_ST;
        float4 _MoveDir;
        float _MovementStrength;
        float _WaveFrequency;
        float _VertexSpeed;
        float _GlowOffset;
        float4 _RimCol;
        float _Falloff;
        float _Transparency;
        sampler2D _FlowMap; float4 _FlowMap_ST;
        float _OffsetAmount;
        float _Speed;
        float _Cutoff;
        void MoveVertex(inout CardInput v) { v.vertex.xyz += _MoveDir.xyz * sin(v.uv.y * _WaveFrequency + _Time.y * _VertexSpeed) * _MovementStrength; }
        #include "../../CardVertex.cginc"
        ENDCG
        Pass {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite On
            CGPROGRAM
            #pragma vertex CardVertex
            #pragma fragment Pixel
            float4 Pixel(CardPixel i) : SV_Target {
                float2 flow = (TEX(_FlowMap, i.uv + _Time.y * _Speed).rg - 0.5) * _OffsetAmount;
                float4 c = TEX(_MainTex, i.uv + flow * 0.1);
                float rim = pow(saturate(1 - abs(normalize(i.normal).z) * _GlowOffset), _Falloff);
                c.rgb += _RimCol.rgb * rim;
                c.a = saturate(c.a * _Transparency);
                clip(c.a - _Cutoff);
                return c;
            }
            ENDCG
        }
    }
}
