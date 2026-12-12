from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('learning', '0001_initial')]
    operations = [
        migrations.AlterField(
            model_name='certificate',
            name='certificate_id',
            field=models.CharField(editable=False, max_length=36, unique=True),
        ),
    ]
