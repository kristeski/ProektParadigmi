from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        ('quiz', '0003_alter_question_correct_option_alter_testresult_user'),
    ]

    operations = [
        migrations.CreateModel(
            name='OpenQuestion',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('prompt_text', models.TextField(verbose_name='Текст на отвореното прашање')),
                ('expected_final_answer', models.CharField(blank=True, help_text='Краток конечен одговор, на пример: x = 3, 5/2, 12 cm².', max_length=255, verbose_name='Очекуван конечен одговор')),
                ('sample_solution', models.TextField(blank=True, help_text='Пример за целосно точно решение чекор по чекор.', verbose_name='Референтно решение')),
                ('grading_rubric', models.TextField(blank=True, help_text='На што треба да внимава AI проверката.', verbose_name='Рубрика за оценување')),
                ('is_active', models.BooleanField(default=True, verbose_name='Активно прашање')),
                ('created_at', models.DateTimeField(default=django.utils.timezone.now)),
            ],
            options={
                'verbose_name': 'Отворено прашање',
                'verbose_name_plural': 'Отворени прашања',
            },
        ),
        migrations.AddField(
            model_name='testresult',
            name='total_questions',
            field=models.PositiveIntegerField(default=20, help_text='Вкупен број на прашања што биле оценети во тој обид.'),
        ),
    ]
