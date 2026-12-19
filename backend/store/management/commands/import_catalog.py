import json
from pathlib import Path
from django.core.management.base import BaseCommand
from django.db import transaction
from store.models import Product
class Command(BaseCommand):
    help = "Import demo products from the repository JSON catalog"
    @transaction.atomic
    def handle(self, *args, **options):
        data = json.loads((Path(__file__).resolve().parents[4]/"products.json").read_text(encoding="utf-8"))
        fields = {f.name for f in Product._meta.fields} - {"id"}
        for item in data:
            Product.objects.update_or_create(id=item["id"], defaults={k:v for k,v in item.items() if k in fields and v is not None})
        self.stdout.write(self.style.SUCCESS(f"Imported {len(data)} products"))
