from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Space, Membership, Project, Task
class WorkspaceTests(TestCase):
    def setUp(self):
        self.user=get_user_model().objects.create_user("member",password="test-password")
        self.space=Space.objects.create(name="Operations")
        self.membership=Membership.objects.create(space=self.space,user=self.user,role="member")
        self.project=Project.objects.create(space=self.space,name="Infrastructure")
        self.client.force_login(self.user)
    def test_create_and_move(self):
        self.assertEqual(self.client.post(f"/projects/{self.project.pk}/new/",{"title":"Backup","status":"todo","priority":"high"}).status_code,302)
        task=Task.objects.get()
        self.assertEqual(self.client.post(f"/projects/{self.project.pk}/tasks/{task.pk}/move/",{"status":"done"}).status_code,302)
        task.refresh_from_db()
        self.assertEqual(task.status,"done")
        self.assertContains(self.client.get(f"/projects/{self.project.pk}/"),"Backup")
    def test_isolation(self):
        other=Project.objects.create(space=Space.objects.create(name="Other"),name="Private")
        self.assertEqual(self.client.get(f"/projects/{other.pk}/").status_code,404)
    def test_viewer_cannot_write(self):
        self.membership.role="viewer"
        self.membership.save()
        self.assertEqual(self.client.post(f"/projects/{self.project.pk}/new/",{"title":"No"}).status_code,403)

    def test_workspace_creation_and_delegation(self):
        response=self.client.post("/spaces/new/",{"name":"New team"})
        self.assertEqual(response.status_code,302)
        space=Space.objects.get(name="New team")
        self.assertTrue(Membership.objects.filter(space=space,user=self.user,role="owner").exists())
        admin=get_user_model().objects.create_user("delegate")
        self.assertEqual(self.client.post(f"/spaces/{space.pk}/members/add/",{"username":"delegate","role":"admin"}).status_code,302)
        self.client.force_login(admin)
        self.assertEqual(self.client.post(f"/spaces/{space.pk}/projects/new/",{"name":"New project"}).status_code,302)
        other=get_user_model().objects.create_user("other")
        self.assertEqual(self.client.post(f"/spaces/{space.pk}/members/add/",{"username":"other","role":"admin"}).status_code,200)
        self.assertFalse(Membership.objects.filter(space=space,user=other).exists())
        owner=Membership.objects.get(space=space,user=self.user)
        self.assertEqual(self.client.post(f"/spaces/{space.pk}/members/{owner.pk}/remove/").status_code,403)
    def test_member_cannot_manage(self):
        self.assertEqual(self.client.post(f"/spaces/{self.space.pk}/projects/new/",{"name":"Forbidden"}).status_code,403)
        self.assertEqual(self.client.post(f"/spaces/{self.space.pk}/members/add/",{"username":"other","role":"viewer"}).status_code,403)

    def test_health(self):
        self.assertEqual(self.client.get("/health/").json(),{"status":"ok"})
