from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('tasks', '0007_userprofile_full_name'),
    ]

    operations = [
        migrations.AddField(
            model_name='task',
            name='manager_comment',
            field=models.TextField(blank=True, verbose_name='Комментарий руководителя'),
        ),
        migrations.AlterField(
            model_name='task',
            name='status',
            field=models.CharField(choices=[('new', 'Новое'), ('accepted', 'Принята'), ('in_progress', 'В процессе'), ('submitted', 'На проверке'), ('revision', 'Доработать'), ('completed', 'Выполнено')], default='new', max_length=20, verbose_name='Статус'),
        ),
        migrations.AlterField(
            model_name='task',
            name='teacher_comment',
            field=models.TextField(blank=True, verbose_name='Комментарий исполнителя'),
        ),
    ]
