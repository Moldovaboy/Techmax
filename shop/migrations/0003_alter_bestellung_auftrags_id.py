import uuid

from django.db import migrations, models


def set_missing_order_ids(apps, schema_editor):
    Bestellung = apps.get_model('shop', 'Bestellung')
    used_ids = set()

    for bestellung in Bestellung.objects.all().order_by('pk'):
        try:
            current_id = uuid.UUID(str(bestellung.auftrags_id))
        except (TypeError, ValueError, AttributeError):
            current_id = None

        if current_id is not None and current_id not in used_ids:
            used_ids.add(current_id)
            continue

        new_id = uuid.uuid4()
        while new_id in used_ids:
            new_id = uuid.uuid4()

        bestellung.auftrags_id = str(new_id)
        bestellung.save(update_fields=['auftrags_id'])
        used_ids.add(new_id)


class Migration(migrations.Migration):
    dependencies = [
        ('shop', '0002_artikel_bild_alter_bestellung_auftrags_id'),
    ]

    operations = [
        migrations.RunPython(set_missing_order_ids, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='bestellung',
            name='auftrags_id',
            field=models.UUIDField(default=uuid.uuid4, editable=False, unique=True),
        ),
    ]
