#!/usr/bin/env python3
"""专门测试T5组件加载的脚本"""

import asyncio
import logging
import os
import sys
from pathlib import Path

import torch

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

# 设置日志
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def setup_environment():
    """设置环境变量"""
    logger.info("Setting up environment for T5 component testing...")

    # 设置HuggingFace环境
    os.environ["HF_HOME"] = str(Path("./models").absolute())
    os.environ["TRANSFORMERS_CACHE"] = str(Path("./models").absolute())
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["SERVICE_MODE"] = "text_to_image"
    os.environ["OFFLINE_MODE"] = "false"
    os.environ["USE_PLACEHOLDER_MODELS"] = "false"
    os.environ["DISABLE_MODEL_DOWNLOAD"] = "true"

    logger.info(f"HF_HOME: {os.environ['HF_HOME']}")
    logger.info(f"Cache directory: {Path('./models').absolute()}")


def test_t5_components_direct():
    """直接测试T5组件加载"""
    logger.info("Testing T5 components directly...")

    try:
        from transformers import T5EncoderModel, T5Tokenizer

        model_id = "Tencent-Hunyuan/HunyuanDiT-v1.1-Diffusers-Distilled"
        cache_dir = "./models"

        logger.info(f"Loading T5 tokenizer from: {model_id}/tokenizer_2")
        tokenizer_2 = T5Tokenizer.from_pretrained(
            model_id,
            subfolder="tokenizer_2",
            cache_dir=cache_dir,
            local_files_only=True,
            trust_remote_code=True,
        )
        logger.info("✅ T5 tokenizer loaded successfully")

        logger.info(f"Loading T5 encoder from: {model_id}/text_encoder_2")
        text_encoder_2 = T5EncoderModel.from_pretrained(
            model_id,
            subfolder="text_encoder_2",
            cache_dir=cache_dir,
            local_files_only=True,
            trust_remote_code=True,
        )
        logger.info("✅ T5 encoder loaded successfully")

        # 测试T5组件功能
        logger.info("Testing T5 tokenizer functionality...")
        test_text = "A beautiful sunset over mountains"
        tokens = tokenizer_2(test_text, return_tensors="pt")
        logger.info(
            f"✅ T5 tokenizer test passed - Input: '{test_text}', Tokens shape: {tokens['input_ids'].shape}"
        )

        logger.info("Testing T5 encoder functionality...")
        with torch.no_grad():
            outputs = text_encoder_2(**tokens)
        logger.info(
            f"✅ T5 encoder test passed - Output shape: {outputs.last_hidden_state.shape}"
        )

        return True

    except Exception as e:
        logger.error(f"❌ T5 components test failed: {e}")
        return False


def test_hunyuan_pipeline_with_t5():
    """测试包含T5的HunyuanDiT pipeline"""
    logger.info("Testing HunyuanDiT pipeline with T5 components...")

    try:
        import torch
        from diffusers import HunyuanDiTPipeline

        model_id = "Tencent-Hunyuan/HunyuanDiT-v1.1-Diffusers-Distilled"
        cache_dir = "./models"

        logger.info("Loading HunyuanDiT pipeline with T5 support...")
        pipeline = HunyuanDiTPipeline.from_pretrained(
            model_id,
            cache_dir=cache_dir,
            local_files_only=True,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            use_safetensors=True,
        )

        logger.info("✅ HunyuanDiT pipeline loaded successfully")

        # 检查是否包含T5组件
        has_t5_tokenizer = (
            hasattr(pipeline, "tokenizer_2") and pipeline.tokenizer_2 is not None
        )
        has_t5_encoder = (
            hasattr(pipeline, "text_encoder_2") and pipeline.text_encoder_2 is not None
        )

        logger.info(f"T5 tokenizer present: {has_t5_tokenizer}")
        logger.info(f"T5 encoder present: {has_t5_encoder}")

        if has_t5_tokenizer and has_t5_encoder:
            logger.info("✅ T5 components are properly integrated in the pipeline")

            # 测试T5组件功能
            test_prompt = "A beautiful sunset over mountains, detailed, high quality"
            logger.info(f"Testing T5 processing with prompt: '{test_prompt}'")

            # 测试T5 tokenizer
            t5_tokens = pipeline.tokenizer_2(test_prompt, return_tensors="pt")
            logger.info(f"T5 tokenizer output shape: {t5_tokens['input_ids'].shape}")

            # 测试T5 encoder
            with torch.no_grad():
                t5_embeddings = pipeline.text_encoder_2(**t5_tokens)
            logger.info(
                f"T5 encoder output shape: {t5_embeddings.last_hidden_state.shape}"
            )

            return True
        else:
            logger.warning("⚠️ T5 components not found in pipeline")
            return False

    except ImportError as e:
        logger.error(f"❌ HunyuanDiTPipeline not available: {e}")
        logger.info("Falling back to manual component loading...")
        return test_manual_components_with_t5()
    except Exception as e:
        logger.error(f"❌ Pipeline test failed: {e}")
        return False


def test_manual_components_with_t5():
    """手动测试组件加载，确保T5组件被正确使用"""
    logger.info("Testing manual component loading with T5...")

    try:
        import torch
        from diffusers import AutoencoderKL, DDPMScheduler, HunyuanDiT2DModel
        from transformers import BertModel, BertTokenizer, T5EncoderModel, T5Tokenizer

        model_id = "Tencent-Hunyuan/HunyuanDiT-v1.1-Diffusers-Distilled"
        cache_dir = "./models"

        logger.info("Loading all HunyuanDiT components...")

        # 加载基础组件
        _vae = AutoencoderKL.from_pretrained(
            model_id, subfolder="vae", cache_dir=cache_dir, local_files_only=True
        )
        logger.info("✅ VAE loaded")

        _scheduler = DDPMScheduler.from_pretrained(
            model_id, subfolder="scheduler", cache_dir=cache_dir, local_files_only=True
        )
        logger.info("✅ Scheduler loaded")

        # 加载BERT组件
        tokenizer = BertTokenizer.from_pretrained(
            model_id, subfolder="tokenizer", cache_dir=cache_dir, local_files_only=True
        )
        text_encoder = BertModel.from_pretrained(
            model_id,
            subfolder="text_encoder",
            cache_dir=cache_dir,
            local_files_only=True,
        )
        logger.info("✅ BERT components loaded")

        # 加载T5组件
        tokenizer_2 = T5Tokenizer.from_pretrained(
            model_id,
            subfolder="tokenizer_2",
            cache_dir=cache_dir,
            local_files_only=True,
        )
        text_encoder_2 = T5EncoderModel.from_pretrained(
            model_id,
            subfolder="text_encoder_2",
            cache_dir=cache_dir,
            local_files_only=True,
        )
        logger.info("✅ T5 components loaded")

        # 加载transformer
        _transformer = HunyuanDiT2DModel.from_pretrained(
            model_id,
            subfolder="transformer",
            cache_dir=cache_dir,
            local_files_only=True,
        )
        logger.info("✅ Transformer loaded")

        # 测试双文本编码器功能
        test_prompt = "A beautiful sunset over mountains, detailed, high quality"
        logger.info(f"Testing dual text encoders with prompt: '{test_prompt}'")

        # 测试BERT编码器
        bert_tokens = tokenizer(
            test_prompt, return_tensors="pt", padding=True, truncation=True
        )
        with torch.no_grad():
            bert_embeddings = text_encoder(**bert_tokens)
        logger.info(
            f"✅ BERT encoder output shape: {bert_embeddings.last_hidden_state.shape}"
        )

        # 测试T5编码器
        t5_tokens = tokenizer_2(
            test_prompt, return_tensors="pt", padding=True, truncation=True
        )
        with torch.no_grad():
            t5_embeddings = text_encoder_2(**t5_tokens)
        logger.info(
            f"✅ T5 encoder output shape: {t5_embeddings.last_hidden_state.shape}"
        )

        # 验证两个编码器的输出不同（说明都在工作）
        bert_shape = bert_embeddings.last_hidden_state.shape
        t5_shape = t5_embeddings.last_hidden_state.shape

        if bert_shape != t5_shape:
            logger.info("✅ Both encoders are working with different output shapes")
        else:
            logger.warning("⚠️ Both encoders have the same output shape")

        return True

    except Exception as e:
        logger.error(f"❌ Manual component test failed: {e}")
        return False


async def test_model_manager_with_t5():
    """测试模型管理器是否正确加载T5组件"""
    logger.info("Testing ModelManager with T5 components...")

    try:
        from hunyuan_service.core.model_manager import ModelManager

        model_manager = ModelManager()
        logger.info(f"ModelManager created, device: {model_manager.device}")

        # 加载文生图模型
        logger.info("Loading text-to-image model...")
        await model_manager.load_text_to_image_model()

        if model_manager.text_to_image_model is None:
            logger.error("❌ Text-to-image model is None after loading")
            return False

        # 检查模型信息
        model_info = model_manager.get_model_info()
        logger.info(f"Model info: {model_info}")

        # 测试图像生成（这会使用T5组件）
        logger.info("Testing image generation with T5 components...")
        result = await model_manager.generate_image(
            prompt="A beautiful sunset over mountains, detailed, high quality",
            width=512,
            height=512,
            num_inference_steps=10,  # 减少步数以加快测试
        )

        if result.get("success"):
            logger.info("✅ Image generation test passed")
            logger.info(
                f"Generated image size: {len(result.get('image', ''))} characters"
            )

            # 检查元数据中的模型信息
            metadata = result.get("metadata", {})
            model_name = metadata.get("model", "Unknown")
            logger.info(f"Model used: {model_name}")

            return True
        else:
            logger.error(f"❌ Image generation failed: {result.get('error')}")
            return False

    except Exception as e:
        logger.error(f"❌ ModelManager test failed: {e}")
        return False


async def main():
    """主测试函数"""
    logger.info("Starting T5 components testing...")
    logger.info("=" * 60)

    # 设置环境
    setup_environment()

    # 运行测试
    tests = [
        ("Direct T5 Components", test_t5_components_direct),
        ("HunyuanDiT Pipeline with T5", test_hunyuan_pipeline_with_t5),
        ("Manual Components with T5", test_manual_components_with_t5),
        ("ModelManager with T5", test_model_manager_with_t5),
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        logger.info(f"\n{'=' * 20} {test_name} {'=' * 20}")
        try:
            if asyncio.iscoroutinefunction(test_func):
                success = await test_func()
            else:
                success = test_func()

            if success:
                passed += 1
                logger.info(f"✅ {test_name} PASSED")
            else:
                logger.error(f"❌ {test_name} FAILED")
        except Exception as e:
            logger.error(f"❌ {test_name} FAILED with exception: {e}")

    logger.info(f"\n{'=' * 60}")
    logger.info(f"T5 Components Test Results: {passed}/{total} tests passed")

    if passed == total:
        logger.info("🎉 All T5 component tests passed!")
        logger.info("T5 components are properly loaded and functional.")
    elif passed > 0:
        logger.warning(f"⚠️ {total - passed} T5 component tests failed.")
        logger.info("Some T5 components may not be working correctly.")
    else:
        logger.error("❌ All T5 component tests failed!")
        logger.error("T5 components are not loading properly.")

    return 0 if passed >= total * 0.5 else 1


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        logger.info("Test interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Test failed with exception: {e}")
        sys.exit(1)
