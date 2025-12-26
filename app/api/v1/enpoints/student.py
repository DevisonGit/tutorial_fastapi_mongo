from http import HTTPStatus
from typing import Annotated

from bson import ObjectId
from fastapi import APIRouter, Body, Depends, HTTPException
from pymongo import ReturnDocument
from pymongo.asynchronous.collection import AsyncCollection

from app.db.mongo import get_collection
from app.schemas.message import Message
from app.schemas.student import (
    Student,
    StudentCollection,
    StudentPublic,
    UpdateStudent,
)

router = APIRouter()
Student = Annotated[Student, Body()]
Collection = Annotated[AsyncCollection, Depends(get_collection)]


@router.post(
    '/',
    response_model=StudentPublic,
    status_code=HTTPStatus.CREATED,
    response_model_by_alias=False,
)
async def create_student(student: Student, collection: Collection):
    new_student = student.model_dump(by_alias=True)
    result = await collection.insert_one(new_student)
    new_student['_id'] = result.inserted_id
    return new_student


@router.get('/', response_model=StudentCollection)
async def read_students(collection: Collection):
    return StudentCollection(students=await collection.find().to_list(10))


@router.get(
    '/{id}', response_model=StudentPublic, response_model_by_alias=False
)
async def read_student(id: str, collection: Collection):
    if (
        student := await collection.find_one({'_id': ObjectId(id)})
    ) is not None:
        return student
    raise HTTPException(
        status_code=HTTPStatus.NOT_FOUND, detail=f'Student {id} not found'
    )


@router.put(
    '/{id}', response_model=StudentPublic, response_model_by_alias=False
)
async def update_student(
    id: str, student: UpdateStudent, collection: Collection
):
    student = {
        k: v
        for k, v in student.model_dump(by_alias=True).items()
        if v is not None
    }
    if len(student) >= 1:
        update_result = await collection.find_one_and_update(
            {'_id': ObjectId(id)},
            {'$set': student},
            return_document=ReturnDocument.AFTER,
        )
        if update_result is not None:
            return update_result
        else:
            raise HTTPException(
                status_code=HTTPStatus.NOT_FOUND,
                detail=f'Student {id} not found',
            )
    if (
        existing_student := await collection.find_one({'_id': ObjectId(id)})
    ) is not None:
        return existing_student
    raise HTTPException(
        status_code=HTTPStatus.NOT_FOUND,
        detail=f'Student {id} not found',
    )


@router.delete('/{id}', response_model=Message)
async def delte_student(id: str, collection: Collection):
    delete_result = await collection.delete_one({'_id': ObjectId(id)})
    if delete_result.deleted_count == 1:
        return {'message': 'Student deleted'}
    raise HTTPException(
        status_code=HTTPStatus.NOT_FOUND,
        detail=f'Student {id} not found',
    )
