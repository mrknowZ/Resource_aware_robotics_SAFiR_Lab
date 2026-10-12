"""Metadata only: never loads or downloads a model, never infers missing provenance."""


def model_record(name, *, checkpoint=None, preprocessing, pixels, requested_revision=None,
                 resolved_revision=None, checkpoint_sha256=None):
    models = {'resnet18': ('torchvision.models.resnet18', 512, 'torchvision / ImageNet-1K when supplied'),
              'dinov2': ('dinov2_vits14', 384, 'facebookresearch/dinov2'),
              'dinov3': ('facebook/dinov3-vits16-pretrain-lvd1689m', 384, 'HuggingFace / facebook')}
    variant, dim, source = models[name]
    return dict(model=name, exact_model_name=variant, source=source,
                checkpoint=str(checkpoint) if checkpoint is not None else None,
                checkpoint_sha256=checkpoint_sha256, requested_revision=requested_revision,
                resolved_revision=resolved_revision,
                revision_status='recorded' if resolved_revision or requested_revision else 'unrecorded',
                preprocessing=preprocessing, pixels=pixels, embedding_size=dim,
                head=[dim, 256, 64, 1], head_activation='ReLU hidden; sigmoid output',
                pooling='global average' if name=='resnet18' else 'mean patch tokens')
