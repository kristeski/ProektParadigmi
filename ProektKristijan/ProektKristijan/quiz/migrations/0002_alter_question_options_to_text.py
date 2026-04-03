from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('quiz', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='question',
            name='option1',
            field=models.TextField(),
        ),
        migrations.AlterField(
            model_name='question',
            name='option2',
            field=models.TextField(),
        ),
        migrations.AlterField(
            model_name='question',
            name='option3',
            field=models.TextField(),
        ),
        migrations.AlterField(
            model_name='question',
            name='option4',
            field=models.TextField(),
        ),
    ]
