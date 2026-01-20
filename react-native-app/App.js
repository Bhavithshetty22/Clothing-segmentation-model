import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { createStackNavigator } from '@react-navigation/stack';
import { StatusBar } from 'expo-status-bar';
import { Ionicons } from '@expo/vector-icons';

// Screens
import UploadScreen from './screens/UploadScreen';
import ProcessingScreen from './screens/ProcessingScreen';
import ResultsScreen from './screens/ResultsScreen';
import WardrobeScreen from './screens/WardrobeScreen';

const Tab = createBottomTabNavigator();
const Stack = createStackNavigator();

function UploadStack() {
  return (
    <Stack.Navigator
      screenOptions={{
        headerStyle: {
          backgroundColor: '#FFFFFF',
        },
        headerTintColor: '#000000',
        headerTitleStyle: {
          fontWeight: '600',
          fontSize: 17,
        },
      }}
    >
      <Stack.Screen 
        name="Upload" 
        component={UploadScreen}
        options={{ title: 'Add to Wardrobe' }}
      />
      <Stack.Screen 
        name="Processing" 
        component={ProcessingScreen}
        options={{ 
          title: 'Processing',
          headerBackTitle: 'Back'
        }}
      />
      <Stack.Screen 
        name="Results" 
        component={ResultsScreen}
        options={{ 
          title: 'Items Added',
          headerBackTitle: 'Back'
        }}
      />
    </Stack.Navigator>
  );
}

export default function App() {
  return (
    <NavigationContainer>
      <StatusBar style="dark" />
      <Tab.Navigator
        screenOptions={({ route }) => ({
          tabBarIcon: ({ focused, color, size }) => {
            let iconName;

            if (route.name === 'UploadTab') {
              iconName = focused ? 'add-circle' : 'add-circle-outline';
            } else if (route.name === 'Wardrobe') {
              iconName = focused ? 'shirt' : 'shirt-outline';
            }

            return <Ionicons name={iconName} size={size} color={color} />;
          },
          tabBarActiveTintColor: '#007AFF',
          tabBarInactiveTintColor: '#8E8E93',
          headerShown: false,
          tabBarStyle: {
            backgroundColor: '#F9F9F9',
            borderTopWidth: 0.5,
            borderTopColor: '#C6C6C8',
            paddingBottom: 5,
            paddingTop: 5,
            height: 60,
          },
          tabBarLabelStyle: {
            fontSize: 12,
            fontWeight: '500',
          },
        })}
      >
        <Tab.Screen 
          name="UploadTab" 
          component={UploadStack}
          options={{ tabBarLabel: 'Add Item' }}
        />
        <Tab.Screen 
          name="Wardrobe" 
          component={WardrobeScreen}
          options={{ tabBarLabel: 'Wardrobe' }}
        />
      </Tab.Navigator>
    </NavigationContainer>
  );
}
