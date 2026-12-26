// Editor preview shader for Gwent premium cards.
// Approximates the real GwentStandard shader for editor preview.
// The real shader is compiled separately and patched in at build time.
Shader "ShaderLibrary/Generic/GwentStandard" {
    Properties {
        // Textures
        _MainTex ("Main Texture", 2D) = "white" {}
        _SecondTex ("Second Texture", 2D) = "white" {}
        _ThirdTex ("Third Texture", 2D) = "black" {}
        _FlowTex ("Flow Texture", 2D) = "white" {}
        _Mask ("Mask", 2D) = "white" {}

        // Float properties
        _AlphaPremultiply ("Alpha Premultiply", Float) = 1
        _AlphaToMask ("Alpha To Mask", Float) = 0
        _Anim ("Anim", Float) = 0
        _BlendOp ("Blend Op", Float) = 0
        _Brightness ("Brightness", Float) = 1
        _BumpScale ("Bump Scale", Float) = 1
        _ColorMask ("Color Mask", Float) = 15
        _Cull ("Cull", Float) = 2
        _Cutoff ("Cutoff", Float) = 0.5
        _DetailNormalMapScale ("Detail Normal Map Scale", Float) = 1
        _DoubleSided ("Double Sided", Float) = 2
        _DstAlphaBlend ("Dst Alpha Blend", Float) = 10
        _DstBlend ("Dst Blend", Float) = 0
        _FlowAnimDist ("Flow Anim Dist", Float) = 0
        _FlowAnimSpeed ("Flow Anim Speed", Float) = 0
        _FramesNum ("Frames Num", Float) = 0
        _FramesX ("Frames X", Float) = 0
        _FramesY ("Frames Y", Float) = 0
        _GlossMapScale ("Gloss Map Scale", Float) = 1
        _Glossiness ("Glossiness", Float) = 0.5
        _GlossyReflections ("Glossy Reflections", Float) = 1
        _MainTex_SSUV ("MainTex SSUV", Float) = 0
        _Mask_SSUV ("Mask SSUV", Float) = 0
        _Metallic ("Metallic", Float) = 0
        _Mode ("Mode", Float) = 0
        _Modifier ("Modifier", Float) = 0
        _Multiplier ("Multiplier", Float) = 1
        _OcclusionStrength ("Occlusion Strength", Float) = 1
        _Offset ("Offset", Float) = 0
        _OVERALL_OPACITY ("Overall Opacity", Float) = 1
        _Overrides ("Overrides", Float) = 0
        _Parallax ("Parallax", Float) = 0.02
        _SecondTex_SSUV ("SecondTex SSUV", Float) = 0
        _SmoothnessTextureChannel ("Smoothness Texture Channel", Float) = 0
        _Special ("Special", Float) = 0
        _SpecularHighlights ("Specular Highlights", Float) = 1
        _SrcAlphaBlend ("Src Alpha Blend", Float) = 1
        _SrcBlend ("Src Blend", Float) = 1
        _TexAnimCageMaxX ("Tex Anim Cage Max X", Float) = 1
        _TexAnimCageMaxY ("Tex Anim Cage Max Y", Float) = 1
        _TexAnimCageMaxZ ("Tex Anim Cage Max Z", Float) = 1
        _TexAnimCageMinX ("Tex Anim Cage Min X", Float) = -1
        _TexAnimCageMinY ("Tex Anim Cage Min Y", Float) = -1
        _TexAnimCageMinZ ("Tex Anim Cage Min Z", Float) = -1
        _ThirdTex_SSUV ("ThirdTex SSUV", Float) = 0
        _TimeMultiplier ("Time Multiplier", Float) = 1
        _UVSec ("UV Sec", Float) = 0
        _ZTest ("Z Test", Float) = 4
        _ZWrite ("Z Write", Float) = 1
        _Displace_Textre ("Displace Texture", 2D) = "bump" {}
        _displace_STR ("Displace Strength", Float) = 0
        _Displace_Time_Mult ("Displace Time Mult", Float) = 0

        // Color properties
        _AplhaRemap ("Alpha Remap", Color) = (0, 1, 1, 1)
        _Color ("Color", Color) = (1, 1, 1, 1)
        _EmissionColor ("Emission Color", Color) = (0, 0, 0, 1)
        _FresnelRemap ("Fresnel Remap", Color) = (0, 1, 1, 1)
        _MainTexUVAnim ("MainTex UV Anim", Color) = (0, 0, 0, 0)
        _MaskRemap ("Mask Remap", Color) = (0, 1, 0, 0)
        _MaskUVAnim ("Mask UV Anim", Color) = (0, 0, 0, 0)
        _SecondTexUVAnim ("SecondTex UV Anim", Color) = (0, 0, 0, 0)
        _SecondTintColor ("Second Tint Color", Color) = (1, 1, 1, 1)
        _ThirdTexUVAnim ("ThirdTex UV Anim", Color) = (0, 0, 0, 0)
        _ThirdTintColor ("Third Tint Color", Color) = (1, 1, 1, 1)
        _TintColor ("Tint Color", Color) = (1, 1, 1, 1)
    }

    SubShader {
        Tags { "Queue"="AlphaTest" "RenderType"="TransparentCutout" }
        LOD 100

        Pass {
            Blend [_SrcBlend] [_DstBlend]
            ZWrite [_ZWrite]
            ZTest [_ZTest]
            Cull [_Cull]
            AlphaToMask [_AlphaToMask]

            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma shader_feature _ALPHATEST_ON
            #pragma shader_feature _FLOWMAP_ON
            #pragma shader_feature _MASKED_ON
            #pragma shader_feature _UVANIM_ON
            #pragma shader_feature _UVDIST_ON

            #include "UnityCG.cginc"

            struct appdata {
                float4 vertex : POSITION;
                float2 uv : TEXCOORD0;
                float4 color : COLOR;
            };

            struct v2f {
                float2 uv : TEXCOORD0;
                float4 vertex : SV_POSITION;
                float4 color : COLOR;
            };

            sampler2D _MainTex;
            float4 _MainTex_ST;
            sampler2D _FlowTex;
            float4 _FlowTex_ST;
            sampler2D _Mask;
            float4 _Mask_ST;
            sampler2D _ThirdTex;
            float4 _ThirdTex_ST;
            fixed4 _Color;
            fixed4 _TintColor;
            fixed4 _ThirdTintColor;
            float _Brightness;
            float _Cutoff;
            float _FlowAnimSpeed;
            float _FlowAnimDist;
            float4 _MainTexUVAnim;
            float4 _ThirdTexUVAnim;
            float _OVERALL_OPACITY;
            float _Multiplier;
            sampler2D _Displace_Textre;
            float4 _Displace_Textre_ST;
            float _displace_STR;
            float _Displace_Time_Mult;

            v2f vert(appdata v) {
                v2f o;
                o.vertex = UnityObjectToClipPos(v.vertex);
                o.uv = TRANSFORM_TEX(v.uv, _MainTex);
                o.color = v.color;
                return o;
            }

            fixed4 frag(v2f i) : SV_Target {
                float2 uv = i.uv;

                // UV animation
                uv += _MainTexUVAnim.xy * _Time.y;

                // UV displacement distortion (used by blood splatter materials)
                #ifdef _UVDIST_ON
                float2 displaceUV = i.uv * _Displace_Textre_ST.xy + _Displace_Textre_ST.zw;
                displaceUV += _Time.y * _Displace_Time_Mult;
                float2 displace = tex2D(_Displace_Textre, displaceUV).rg * 2.0 - 1.0;
                uv += displace * _displace_STR;
                #endif

                // Flowmap distortion
                #ifdef _FLOWMAP_ON
                float2 flowDir = tex2D(_FlowTex, i.uv).rg * 2.0 - 1.0;
                float phase = frac(_Time.y * _FlowAnimSpeed);
                uv += flowDir * phase * _FlowAnimDist;
                #endif

                fixed4 col = tex2D(_MainTex, uv) * _Color * _TintColor * i.color;
                col.rgb *= _Brightness;

                // Mask texture support (used by blood/VFX materials)
                #ifdef _MASKED_ON
                fixed maskVal = tex2D(_Mask, i.uv).r;
                col.a *= maskVal;
                #endif

                // Third texture layer with UV animation (blood overlay, etc.)
                #ifdef _UVANIM_ON
                float2 thirdUV = i.uv + _ThirdTexUVAnim.xy * _Time.y;
                fixed4 thirdCol = tex2D(_ThirdTex, thirdUV) * _ThirdTintColor;
                col.rgb += thirdCol.rgb * thirdCol.a;
                #endif

                // Overall opacity control (used by transparent VFX materials)
                col.a *= _OVERALL_OPACITY * _Multiplier;

                #ifdef _ALPHATEST_ON
                clip(col.a - _Cutoff);
                #endif

                return col;
            }
            ENDCG
        }
    }
}
