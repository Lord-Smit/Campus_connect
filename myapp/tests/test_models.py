from django.test import TestCase
from django.contrib.auth.models import User
from myapp.models import Student, Faculty, Event, StudentEventRegistration
from django.db.utils import IntegrityError
from django.utils import timezone

class EventManagementSchemaTest(TestCase):
    def setUp(self):
        # Create a Faculty
        self.faculty_user = User.objects.create_user(username='faculty', password='password')
        self.faculty = Faculty.objects.create(
            user=self.faculty_user,
            name="Dr. Smith",
            faculty_id="F001",
            department="CS",
            designation="Professor"
        )

        # Create an Event
        self.event = Event.objects.create(
            event_name="Tech Symposium",
            event_description="A tech event",
            event_date=timezone.now().date(),
            event_time=timezone.now().time(),
            event_venue="Main Hall",
            created_by=self.faculty
        )

        # Create a Student
        self.student_user = User.objects.create_user(username='student', password='password')
        self.student = Student.objects.create(
            user=self.student_user,
            name="John Doe",
            roll_no="S001",
            department="CS",
            year="3rd",
            phone="1234567890"
        )

    def test_student_fields(self):
        """Test that student has the new fields"""
        student = Student.objects.get(roll_no="S001")
        self.assertEqual(student.department, "CS")
        self.assertEqual(student.year, "3rd")
        self.assertEqual(student.phone, "1234567890")

    def test_registration_creation(self):
        """Test creating a registration with new fields"""
        registration = StudentEventRegistration.objects.create(
            student=self.student,
            event=self.event,
            phone="0987654321",
            team_name="Alpha",
            additional_notes="Vegetarian"
        )
        self.assertEqual(registration.phone, "0987654321")
        self.assertEqual(registration.team_name, "Alpha")
        self.assertEqual(registration.additional_notes, "Vegetarian")
        self.assertIsNotNone(registration.timestamp)

    def test_unique_registration(self):
        """Test that a student cannot register for the same event twice"""
        StudentEventRegistration.objects.create(
            student=self.student,
            event=self.event
        )
        with self.assertRaises(IntegrityError):
            StudentEventRegistration.objects.create(
                student=self.student,
                event=self.event
            )

    def test_cascade_delete_event(self):
        """Test that registrations are deleted when event is deleted"""
        StudentEventRegistration.objects.create(
            student=self.student,
            event=self.event
        )
        self.assertEqual(StudentEventRegistration.objects.count(), 1)
        self.event.delete()
        self.assertEqual(StudentEventRegistration.objects.count(), 0)

    def test_cascade_delete_student(self):
        """Test that registrations are deleted when student is deleted"""
        StudentEventRegistration.objects.create(
            student=self.student,
            event=self.event
        )
        self.assertEqual(StudentEventRegistration.objects.count(), 1)
        self.student.delete()
        self.assertEqual(StudentEventRegistration.objects.count(), 0)
