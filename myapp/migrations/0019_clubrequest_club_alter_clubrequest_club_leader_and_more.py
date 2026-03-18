# Recreated manually — this migration was missing from the filesystem.
# It bridges 0018 → 0020 and adds:
#   - ClubRequest.club (ForeignKey to Club, nullable)
#   - alters ClubRequest.club_leader to allow blank/null

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('myapp', '0018_rename_content_studymaterial_description_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='clubrequest',
            name='club',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='club_requests',
                to='myapp.club',
            ),
        ),
        migrations.AlterField(
            model_name='clubrequest',
            name='club_leader',
            field=models.CharField(blank=True, max_length=100, null=True),
        ),
    ]
