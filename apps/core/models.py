from django.core.validators import RegexValidator
from django.db import models


class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


# ponytail: named SourceApplication so tables match HayOps and its data restores as-is.
class SourceApplication(TimestampedModel):
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    is_active = models.BooleanField(default=True)
    github_repo = models.CharField(
        max_length=100,
        blank=True,
        validators=[RegexValidator(r"^[\w.-]+/[\w.-]+$", "Use owner/name, e.g. acme/widgets.")],
        help_text='GitHub "owner/name" that testbench bugs are filed against',
    )

    def __str__(self):
        return self.name
