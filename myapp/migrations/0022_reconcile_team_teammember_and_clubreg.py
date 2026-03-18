
# Manually authored migration 0022.
# Reconciles the Team / TeamMember models with their 0021 state and also
# adds unique_together for StudentClubRegistration.
#
# Changes:
#   Team:
#       - Remove total_members, student_class, status
#       - ALTER sport    → nullable (null=True, blank=True)
#       - ALTER captain  → nullable, related_name 'captained_teams'
#   TeamMember:
#       - Remove student_name, roll_no, student_class, phone, is_captain, created_at
#       - Add    student FK → Student (non-nullable; safe because table is empty in dev)
#       - Remove old ordering meta
#       - Add    unique_together ('team', 'student')
#   StudentClubRegistration:
#       - Add unique_together ('student', 'club')

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('myapp', '0021_team_teammember'),
    ]

    operations = [

        # ─────────────────────────────────────────────
        # 1. Team — remove extra fields
        # ─────────────────────────────────────────────
        migrations.RemoveField(
            model_name='team',
            name='total_members',
        ),
        migrations.RemoveField(
            model_name='team',
            name='student_class',
        ),
        migrations.RemoveField(
            model_name='team',
            name='status',
        ),

        # 2. Team — make sport nullable
        migrations.AlterField(
            model_name='team',
            name='sport',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='teams',
                to='myapp.sport',
            ),
        ),

        # 3. Team — make captain nullable + fix related_name
        migrations.AlterField(
            model_name='team',
            name='captain',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='captained_teams',
                to='myapp.student',
            ),
        ),

        # ─────────────────────────────────────────────
        # 4. TeamMember — remove all old fields
        # ─────────────────────────────────────────────
        migrations.RemoveField(
            model_name='teammember',
            name='student_name',
        ),
        migrations.RemoveField(
            model_name='teammember',
            name='roll_no',
        ),
        migrations.RemoveField(
            model_name='teammember',
            name='student_class',
        ),
        migrations.RemoveField(
            model_name='teammember',
            name='phone',
        ),
        migrations.RemoveField(
            model_name='teammember',
            name='is_captain',
        ),
        migrations.RemoveField(
            model_name='teammember',
            name='created_at',
        ),

        # 5a. TeamMember — add student FK as nullable first (safe for existing rows)
        migrations.AddField(
            model_name='teammember',
            name='student',
            field=models.ForeignKey(
                null=True,
                blank=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='team_memberships',
                to='myapp.student',
            ),
        ),

        # 5b. Now make it non-nullable (table should be empty in dev)
        migrations.AlterField(
            model_name='teammember',
            name='student',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='team_memberships',
                to='myapp.student',
            ),
        ),

        # 6. TeamMember — clear old ordering, add unique_together
        migrations.AlterModelOptions(
            name='teammember',
            options={},
        ),
        migrations.AlterUniqueTogether(
            name='teammember',
            unique_together={('team', 'student')},
        ),

        # ─────────────────────────────────────────────
        # 7. StudentClubRegistration — add unique_together
        # ─────────────────────────────────────────────
        migrations.AlterUniqueTogether(
            name='studentclubregistration',
            unique_together={('student', 'club')},
        ),
    ]
