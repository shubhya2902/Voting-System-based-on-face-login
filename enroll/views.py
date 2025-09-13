from lib2to3.fixes.fix_input import context

from django.shortcuts import render

# Create your views here.
from django.shortcuts import render

# Create your views here.
from urllib import request
from .models import *

import cv2
import numpy as np
import os
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import newuser



def index(request):
    return render(request, 'base.html')




def user_login(request):
    if request.method == 'POST':
        Username = request.POST['Username']
        pass1 = request.POST['pass1']

        # Check if the Aadhaar number and password match an existing student
        student = newuser.objects.filter(Username=Username, pass1=pass1).first()
        if student:
            # Set the student ID in the session to keep the student logged in
            request.session['student_id'] = student.id
            messages.success(request, f"Hello {Username}, Logged in Successfully")
            return redirect('userhome')

        messages.error(request,"Invalid UserId Or Password")
        return render(request, 'login.html')

    # return render(request, 'login.html')
    return render(request,'login.html')


def face_login(request):
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    recognizer = cv2.face.LBPHFaceRecognizer_create()

    if not os.path.exists('face_model/classifier.xml'):
        messages.error(request, 'Face model not found. Please register first.')
        return redirect('navbar')

    recognizer.read('face_model/classifier.xml')

    cap = cv2.VideoCapture(0)
    recognized_user = None

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            face = gray[y:y+h, x:x+w]
            face_resized = cv2.resize(face, (400, 400))
            id_, conf = recognizer.predict(face_resized)
            confidence = int(100 * (1 - conf / 300))

            try:
                user = newuser.objects.get(id=id_)
                if confidence > 75:
                    recognized_user = user
                    cv2.putText(frame, f"User: {user.Username}", (x, y - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                else:
                    cv2.putText(frame, "Unknown", (x, y - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)

                cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
            except newuser.DoesNotExist:
                pass

        cv2.imshow("Face Login - Press Enter to confirm or Q to quit", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == 13:  # Enter key
            break
        elif key == ord('q') or key == ord('Q'):
            recognized_user = None  # Ensure login doesn't proceed
            break

    cap.release()
    cv2.destroyAllWindows()

    if recognized_user:
        request.session['user_id'] = recognized_user.id
        request.session['username'] = recognized_user.Username
        messages.success(request, f'Welcome back, {recognized_user.Username}!')
        return redirect('userhome')
    else:
        messages.error(request, 'Face not recognized or login cancelled.')
        return redirect('navbar')




def user_registration(request):
    if request.method == 'POST':
        Username = request.POST['Username']
        fname = request.POST['fname']
        lname = request.POST['lname']
        email = request.POST['email']
        pass1 = request.POST['pass1']
        pass2 = request.POST['pass2']

        if newuser.objects.filter(Username=Username).exists():
            messages.warning(request, 'Username already exists')
            return redirect('registration')
        else:
            new_user = newuser(Username=Username, fname=fname, lname=lname, email=email, pass1=pass1, pass2=pass2)
            new_user.save()
            user_id = new_user.id

            # ====== FACE SCANNING ======
            face_classifier = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

            cap = cv2.VideoCapture(0)
            count = 0
            dataset_path = f'media/dataset/{user_id}'
            os.makedirs(dataset_path, exist_ok=True)

            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = face_classifier.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4)

                for (x, y, w, h) in faces:
                    margin = 30
                    x1 = max(0, x - margin)
                    y1 = max(0, y - margin)
                    x2 = min(frame.shape[1], x + w + margin)
                    y2 = min(frame.shape[0], y + h + margin)
                    face = frame[y1:y2, x1:x2]

                    if face is not None:
                        count += 1
                        face_resized = cv2.resize(face, (400, 400))
                        gray_face = cv2.cvtColor(face_resized, cv2.COLOR_BGR2GRAY)
                        file_name_path = os.path.join(dataset_path, f'{count}.jpg')
                        cv2.imwrite(file_name_path, gray_face)

                        cv2.putText(frame, f"Capturing {count}/50", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)
                        cv2.imshow('Face Cropper', frame)

                if cv2.waitKey(1) == 13 or count >= 50:
                    break

            cap.release()
            cv2.destroyAllWindows()

            # ====== MODEL TRAINING ======
            def train_model():
                data_dir = "media/dataset/"
                faces = []
                labels = []

                for user_folder in os.listdir(data_dir):
                    user_path = os.path.join(data_dir, user_folder)
                    if not os.path.isdir(user_path):
                        continue
                    for image_file in os.listdir(user_path):
                        image_path = os.path.join(user_path, image_file)
                        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
                        if image is None:
                            continue
                        faces.append(np.asarray(image, dtype=np.uint8))
                        labels.append(int(user_folder))

                if faces and labels:
                    model = cv2.face.LBPHFaceRecognizer_create()
                    model.train(faces, np.array(labels))
                    os.makedirs('face_model', exist_ok=True)
                    model.save('face_model/classifier.xml')

            train_model()

            messages.success(request, f'User {Username} registered and face data saved!')
            return redirect('user_login')

    return render(request, 'register.html')



def logout(request):
    request.session.flush()             # Clears all session data (including temp_user_id)
    messages.success(request, "Successfully logged out!")
    return redirect('navbar')

def userhome(request):
    user_id = request.session.get('user_id')  # Use .get() to avoid KeyError
    if not user_id:
        messages.error(request, 'Session expired or invalid. Please log in again.')
        return redirect('navbar')

    user = newuser.objects.get(id=user_id)
    fname = user.fname
    return render(request, 'user_home.html', {"fname": fname.capitalize()})


def selectelection(request):
    return render(request,'vote.html')


def submit_area1(request):
    if request.method == 'POST':
        election_type = request.POST.get('election_type')
        try:
            election = Election.objects.get(election_type=election_type)
        except Election.DoesNotExist:
            messages.error(request, f"{election_type} election is not available. Select Another")
            return redirect('select-election')

        if election.is_closed:
            messages.warning(request, f"The {election_type} election is currently closed.")
            return redirect('select-election')

        return render(request, 'select_area.html', {
            'election_type': election.election_type,
            'areas': election.areas
        })

    return redirect('select-election')



def submit_area(request):
    if request.method == 'POST':
        election_type = request.POST.get('election_type')
        area = request.POST.get('area')

        try:
            election = Election.objects.get(election_type=election_type)
        except Election.DoesNotExist:
            messages.error(request, f"{election_type} election not found.")
            return redirect('select-election')

        if area not in election.areas:
            messages.error(request, f"{area} is not a valid area for the {election_type} election.")
            return redirect('select-election')

        return render(request, 'party_vote.html', {
            'election_type': election_type,
            'area': area,
            'parties': election.parties
        })

    return redirect('select-election')


def submit_party_vote(request):
    if request.method == 'POST':
        election_type = request.POST.get('election_type')
        area = request.POST.get('area')
        party = request.POST.get('party')

        print(area,party)

        user = request.session['user_id']

        try:
            election = Election.objects.get(election_type=election_type)
        except Election.DoesNotExist:
            messages.error(request, f"Election {election_type} not found.")
            return redirect('select-election')

        if area not in election.areas or party not in election.parties:
            messages.error(request, "Invalid area or party selection.")
            return redirect('select-election')

        # Check if user already voted
        already_voted = Vote.objects.filter(user=user, election_type=election_type, area=area).exists()
        if already_voted:
            messages.error(request, f"You have already voted in the {election_type} election for {area}.")
            return redirect('select-election')

        # Save vote
        Vote.objects.create(user=user, election_type=election_type, area=area, party=party)
        return render(request, 'thank_you.html', {
            'election_type': election_type,
            'area': area,
            'party': party
        })

    return redirect('select-election')

from django.db.models import Count

def election_results(request):
    results = Vote.objects.values('election_type', 'area', 'party') \
        .annotate(total_votes=Count('id')) \
        .order_by('election_type', 'area', '-total_votes')

    return render(request, 'results.html', {'results': results})


def create_election_view(request):
    if request.method == 'POST':
        election_type = request.POST.get('election_type', '').strip()
        areas_raw = request.POST.get('areas', '').strip()
        parties_list = request.POST.getlist('parties[]')  # this is the key part

        if not election_type or not areas_raw or not parties_list:
            messages.error(request, "All fields are required.")
            return render(request, 'create_election.html')

        areas_list = [a.strip() for a in areas_raw.split(',') if a.strip()]

        # Create and save the election
        Election.objects.create(
            election_type=election_type,
            areas=areas_list,
            parties=parties_list
        )

        messages.success(request, f"{election_type} election created successfully.")
        return redirect('create_election')

    return render(request, 'create_election.html')

def view_elections(request):
    election_details = Election.objects.all()
    context = {
        'election_details':election_details
    }
    return render(request,'view_elections.html',context)


def stopelection(request,elc_id):
    obj = Election.objects.get(id=elc_id)

    obj.is_closed = True
    obj.save()
    messages.success(request, "Election Stopped Successfully")
    return redirect(view_elections)

def startelection(request,elc_id):
    obj = Election.objects.get(id=elc_id)

    obj.is_closed = False
    obj.save()
    messages.success(request, "Election Started Successfully")
    return redirect(view_elections)


def deleteelection(elc_id):
    election = Election.objects.filter(id=elc_id).first()
    if election:
        election.delete()
        messages.success(request, "Election Deleted Successfully")
        return redirect('view-elections')  # Redirect to a list of reviews or another page
    else:
        messages.error(request, "Something Went Wrong. Please Try Later... ")
        return redirect('view-elections')  # Redirect to a list of reviews or another page


def admin_login(request):
    if request.method== 'POST':
        try:
            Userdetailes=student.objects.get(Username=request.POST['Username'], pass1=request.POST['pass1'])
            print("Username=",Userdetailes)
            request.session['Username']=Userdetailes.Username
            messages.success(request,"successfully login")
            return redirect('admin_home')
        except student.DoesNotExist as e:   
            messages.error(request,"Username/ Password Invalied...!")
   
    return render(request,'admin_login.html')


def admin_registration(request):
    if request.method == 'POST':
        Username=request.POST['Username']
        fname=request.POST['fname']
        lname=request.POST['lname']
        email=request.POST['email']
        pass1=request.POST['pass1']
        pass2=request.POST['pass2']
        if student.objects.filter(Username=Username).exists():
            messages.warning(request,'Username is already exists')
            return redirect('admin_registration')
        else:
            student(Username=Username, fname=fname, lname=lname, email=email, pass1=pass1, pass2=pass2).save()
            messages.success(request, 'The new user '+request.POST['Username']+ " IS saved successfully..!")
            return redirect('admin_login')
    else:
         return render(request,'admin_register.html')


def admin_logout(request):
    # logout(request)
    messages.success(request,"successfully logout..!")
    return redirect('navbar')



def admin_home(request):
    return render(request,'admin_home.html')




def user_contact(request):
    if request.method=='POST':
        names=request.POST['names']
        email=request.POST['email']
        phone=request.POST['phone']
        desc=request.POST['desc']
        contacts= Contact(names=names,email=email,phone=phone,desc=desc)
        contacts.save()    
        return redirect('user_contact')
    else:
        return render(request,'user_contact.html')


def user_about(request):
    return render(request,'about.html')



def view_user(request):
    form=newuser.objects.all()
    return render(request,'view_user.html' , {'forms':form})