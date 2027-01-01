package com.example.aiappbuilder

import android.app.Activity
import android.os.Bundle
import android.view.Gravity
import android.widget.TextView

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val message = TextView(this)
        message.text = getString(R.string.app_name)
        message.textSize = 24f
        message.gravity = Gravity.CENTER
        setContentView(message)
    }
}
